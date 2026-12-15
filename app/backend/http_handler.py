"""HTTP request handling for Satellys routes and static frontend assets."""

import ipaddress
import json
import os
import secrets
import sqlite3
import time
from datetime import datetime
from http.cookies import SimpleCookie
from http.server import SimpleHTTPRequestHandler

import requests

if __package__:
    from .api_routes import POST_ROUTES, dispatch_get, dispatch_post
    from .storage import persistent_store
else:
    from api_routes import POST_ROUTES, dispatch_get, dispatch_post
    from storage import persistent_store

BROWSER_SESSION_TTL = 30 * 24 * 60 * 60
BROWSER_SESSION_COOKIE = "__Host-satellys_session"
MAX_REQUEST_BYTES = 1024 * 1024


class SatellysHandler(SimpleHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(30)

    def translate_path(self, path):
        requested = os.path.abspath(super().translate_path(path))
        frontend_root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend"))
        try:
            if os.path.commonpath((frontend_root, requested)) == frontend_root:
                return requested
        except ValueError:
            pass
        return os.path.join(frontend_root, "__not_found__")

    def list_directory(self, path):
        self.send_error(404, "Ressource introuvable")
        return None

    def end_headers(self):
        origin = self.headers.get("Origin")
        if origin and origin in self.allowed_origins():
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def _browser_session_token(self):
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get("Cookie", ""))
        except Exception:
            return ""
        item = cookie.get(BROWSER_SESSION_COOKIE)
        return item.value if item else ""

    def _get_browser_session(self):
        token = self._browser_session_token()
        if not token:
            return {}
        try:
            state = persistent_store.load_session(token)
        except (OSError, sqlite3.Error):
            return {}
        if not state:
            self.pending_cookie = f"{BROWSER_SESSION_COOKIE}=; Path=/; Max-Age=0; Secure; HttpOnly; SameSite=Strict"
            return {}
        try:
            persistent_store.save_session(token, state, int(time.time()) + BROWSER_SESSION_TTL)
        except (OSError, sqlite3.Error):
            return {}
        self.pending_cookie = f"{BROWSER_SESSION_COOKIE}={token}; Path=/; Max-Age={BROWSER_SESSION_TTL}; Secure; HttpOnly; SameSite=Strict"
        return state

    def _save_browser_session(
        self,
        student_number=None,
        password=None,
        calypso_username=None,
        calypso_password=None,
        gpu_profile=None,
    ):
        existing = self._get_browser_session()
        token = self._browser_session_token()
        if not token or not existing:
            token = secrets.token_urlsafe(32)
        state = {
            key: existing.get(key, "")
            for key in ("numeroEtudiant", "password", "calypsoUsername", "calypsoPassword", "gpuProfile")
        }
        values = {
            "numeroEtudiant": student_number,
            "password": password,
            "calypsoUsername": calypso_username,
            "calypsoPassword": calypso_password,
        }
        for key, value in values.items():
            if value is not None:
                state[key] = value
        if gpu_profile is not None:
            state["gpuProfile"] = gpu_profile
        persistent_store.save_session(token, state, int(time.time()) + BROWSER_SESSION_TTL)
        self.pending_cookie = f"{BROWSER_SESSION_COOKIE}={token}; Path=/; Max-Age={BROWSER_SESSION_TTL}; Secure; HttpOnly; SameSite=Strict"

    def _clear_browser_session(self):
        token = self._browser_session_token()
        try:
            persistent_store.delete_session(token)
        except (OSError, sqlite3.Error):
            pass
        self.pending_cookie = f"{BROWSER_SESSION_COOKIE}=; Path=/; Max-Age=0; Secure; HttpOnly; SameSite=Strict"

    @staticmethod
    def _browser_session_is_authenticated(state):
        return bool(state.get("numeroEtudiant") and state.get("password"))

    def _homework_owner_hash(self, state):
        return persistent_store.owner_hash(str(state["numeroEtudiant"]))

    @staticmethod
    def _homework_text(value, name, maximum, required=False):
        value = str(value or "").strip()
        if required and not value:
            raise ValueError(f"{name} obligatoire.")
        if len(value) > maximum:
            raise ValueError(f"{name} trop long.")
        return value

    @staticmethod
    def _homework_date(value):
        value = str(value or "").strip()
        if not value:
            return ""
        try:
            return datetime.strptime(value, "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError as error:
            raise ValueError("Date d'échéance invalide.") from error

    def _send_homework(self, owner_hash):
        self.send_json(200, {"items": persistent_store.homework_list(owner_hash)})

    def _send_course_marks(self, owner_hash):
        self.send_json(200, {"items": persistent_store.course_marks(owner_hash)})

    def do_OPTIONS(self):
        origin = self.headers.get("Origin")
        if origin and origin not in self.allowed_origins():
            self.send_json(403, {"error": "Origine non autorisée."})
            return
        self.send_response(204)
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def allowed_origins(self):
        hosts = {self.headers.get("Host", "")}
        try:
            peer = ipaddress.ip_address(self.client_address[0].split("%", 1)[0])
        except ValueError:
            peer = None
        if peer and peer.is_loopback:
            forwarded_host = self.headers.get("X-Forwarded-Host", "").split(",", 1)[0].strip()
            if forwarded_host and "/" not in forwarded_host and "\\" not in forwarded_host:
                hosts.add(forwarded_host)
        origins = {"capacitor://localhost"}
        for host in hosts:
            if host:
                origins.add(f"http://{host}")
                origins.add(f"https://{host}")
        return origins

    def request_origin_is_allowed(self):
        origin = self.headers.get("Origin")
        if not origin:
            return True
        return origin in self.allowed_origins()

    def do_GET(self):
        route = self.path.split("?", 1)[0]
        if route == "/":
            self.send_response(302)
            self.send_header("Location", "/app/frontend/index.html")
            self.end_headers()
            return
        if dispatch_get(self, route):
            return
        super().do_GET()

    def do_POST(self):
        route = self.path.split("?", 1)[0]
        if route not in POST_ROUTES:
            self.send_error(404, "Route inconnue")
            return
        if self.headers.get_content_type() != "application/json":
            self.send_json(415, {"error": "Le proxy attend une requête JSON."})
            return
        if not self.request_origin_is_allowed():
            self.send_json(403, {"error": "Origine non autorisée."})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 0 or length > MAX_REQUEST_BYTES:
                self.send_json(413, {"error": "Requête trop volumineuse."})
                return
            request_data = json.loads(self.rfile.read(length))
            if not isinstance(request_data, dict):
                self.send_json(400, {"error": "Le corps JSON doit être un objet."})
                return
            dispatch_post(self, route, request_data)
        except (KeyError, ValueError, json.JSONDecodeError, requests.RequestException, RuntimeError) as error:
            self.send_json(400, {"error": str(error)})

    def send_json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        cookie = getattr(self, "pending_cookie", None)
        if cookie:
            self.send_header("Set-Cookie", cookie)
            self.pending_cookie = None
        self.end_headers()
        self.wfile.write(body)
