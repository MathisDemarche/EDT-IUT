import json
import hashlib
import ipaddress
import os
import secrets
import sqlite3
import threading
import time
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie

import requests

if __package__:
    from .calypso_client import get_notes
    from .gpu_client import get_absences, get_session
    from .schedule_service import get_schedule
    from .storage import homework_expiry_worker, persistent_store
else:
    from calypso_client import get_notes
    from gpu_client import get_absences, get_session
    from schedule_service import get_schedule
    from storage import homework_expiry_worker, persistent_store


BROWSER_SESSION_TTL = 30 * 24 * 60 * 60
BROWSER_SESSION_COOKIE = "__Host-satellys_session"
ABSENCE_TTL = 300
NOTES_TTL = 300
MAX_REQUEST_BYTES = 1024 * 1024
ABSENCE_SCHEMA_VERSION = 2
absence_cache = {}
notes_cache = {}
session_cache_lock = threading.Lock()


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
        if route == "/api/session":
            state = self._get_browser_session()
            authenticated = self._browser_session_is_authenticated(state)
            self.send_json(200, {
                "authenticated": authenticated,
                "numeroEtudiant": state.get("numeroEtudiant", "") if authenticated else "",
                "hasCalypso": bool(state.get("calypsoUsername") and state.get("calypsoPassword")),
                "calypsoUsername": state.get("calypsoUsername", ""),
                "gpuProfile": state.get("gpuProfile") if isinstance(state.get("gpuProfile"), dict) else {},
                "expiresInDays": 30 if authenticated else 0,
            })
            return
        if route == "/api/homework":
            state = self._get_browser_session()
            if not self._browser_session_is_authenticated(state):
                self.send_json(401, {"error": "Connecte-toi pour consulter tes devoirs."})
                return
            try:
                self._send_homework(self._homework_owner_hash(state))
            except (OSError, sqlite3.Error) as error:
                self.send_json(503, {"error": f"Devoirs indisponibles : {error}"})
            return
        if route == "/api/course-marks":
            state = self._get_browser_session()
            if not self._browser_session_is_authenticated(state):
                self.send_json(401, {"error": "Connecte-toi pour consulter tes évaluations."})
                return
            try:
                self._send_course_marks(self._homework_owner_hash(state))
            except (OSError, sqlite3.Error) as error:
                self.send_json(503, {"error": f"Évaluations indisponibles : {error}"})
            return
        if route == "/api/health":
            self.send_json(200, {
                "ok": True,
                "service": "satellys-proxy",
                "timestamp": datetime.now().isoformat(timespec="seconds"),
            })
            return
        super().do_GET()

    def do_POST(self):
        route = self.path.split("?", 1)[0]
        if route not in ("/api/emploi-du-temps", "/api/absences", "/api/notes", "/api/homework", "/api/course-marks", "/api/session/logout"):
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
            if route == "/api/session/logout":
                self._clear_browser_session()
                self.send_json(200, {"ok": True})
                return
            browser_state = self._get_browser_session()
            if route == "/api/homework":
                if not self._browser_session_is_authenticated(browser_state):
                    self.send_json(401, {"error": "Connecte-toi pour modifier tes devoirs."})
                    return
                owner_hash = self._homework_owner_hash(browser_state)
                action = str(request_data.get("action", "")).lower()
                if action == "add":
                    persistent_store.homework_add(
                        owner_hash,
                        self._homework_text(request_data.get("title"), "Titre", 140, required=True),
                        self._homework_text(request_data.get("course"), "Matière", 140),
                        self._homework_date(request_data.get("dueDate")),
                        self._homework_text(request_data.get("notes"), "Détails", 2000),
                    )
                elif action in ("complete", "delete"):
                    homework_id = request_data.get("id")
                    if isinstance(homework_id, bool) or not isinstance(homework_id, int) or homework_id < 1:
                        raise ValueError("Devoir invalide.")
                    if action == "complete":
                        persistent_store.homework_complete(owner_hash, homework_id, request_data.get("completed") is True)
                    else:
                        persistent_store.homework_delete(owner_hash, homework_id)
                else:
                    raise ValueError("Action devoir inconnue.")
                self._send_homework(owner_hash)
                return
            if route == "/api/course-marks":
                if not self._browser_session_is_authenticated(browser_state):
                    self.send_json(401, {"error": "Connecte-toi pour modifier tes évaluations."})
                    return
                course_key = self._homework_text(request_data.get("courseKey"), "Cours", 300, required=True)
                if "isDs" not in request_data or not isinstance(request_data["isDs"], bool):
                    raise ValueError("Marquage d'évaluation invalide.")
                owner_hash = self._homework_owner_hash(browser_state)
                persistent_store.set_course_mark(owner_hash, course_key, request_data["isDs"])
                self._send_course_marks(owner_hash)
                return
            student_number = str(request_data.get("numeroEtudiant", "") or browser_state.get("numeroEtudiant", "")).strip()
            password = str(request_data.get("password", "") or browser_state.get("password", ""))
            calypso_username = str(request_data.get("calypsoUsername", "") or browser_state.get("calypsoUsername", "")).strip()
            calypso_password = str(request_data.get("calypsoPassword", "") or browser_state.get("calypsoPassword", ""))
            if len(student_number) > 64 or len(password) > 1024 or len(calypso_username) > 256 or len(calypso_password) > 1024:
                self.send_json(413, {"error": "Identifiants trop longs."})
                return
            week = str(request_data.get("semaine", "42"))
            year = str(request_data.get("annee", "2026"))
            force_refresh = request_data.get("forceRefresh") is True

            if route == "/api/notes":
                if not calypso_username or not calypso_password:
                    self.send_json(200, {
                        "authenticated": False,
                        "needs_credentials": True,
                        "message": "Identifiants Calypso obligatoires.",
                    })
                    return
                requested_semester_id = str(request_data.get("semesterId", "") or "").strip()
                if len(requested_semester_id) > 128:
                    self.send_json(400, {"error": "Semestre invalide."})
                    return
                notes_key = (
                    calypso_username,
                    hashlib.sha256(calypso_password.encode("utf-8")).digest(),
                    requested_semester_id,
                )
                now = time.monotonic()
                with session_cache_lock:
                    cached_notes = notes_cache.get(notes_key)
                    if cached_notes and not force_refresh and now - cached_notes[0] < NOTES_TTL:
                        self.send_json(200, cached_notes[1])
                        return
                notes = get_notes(calypso_username, calypso_password, requested_semester_id)
                if notes.get("authenticated"):
                    with session_cache_lock:
                        expired = [key for key, value in notes_cache.items() if now - value[0] >= NOTES_TTL]
                        for key in expired:
                            notes_cache.pop(key, None)
                        if len(notes_cache) >= 64:
                            notes_cache.pop(next(iter(notes_cache)))
                        notes_cache[notes_key] = (time.monotonic(), notes)
                    self._save_browser_session(
                        student_number if student_number and password else None,
                        password if student_number and password else None,
                        calypso_username,
                        calypso_password,
                    )
                self.send_json(200, notes)
                return

            if not student_number or not password:
                raise ValueError("Numéro étudiant et mot de passe Satellys obligatoires.")

            if route == "/api/absences":
                password_fingerprint = hashlib.sha256(
                    password.encode("utf-8")
                ).hexdigest()
                absence_key = (
                    student_number,
                    password_fingerprint,
                    year,
                    ABSENCE_SCHEMA_VERSION,
                )
                now = time.monotonic()
                with session_cache_lock:
                    cached_absences = absence_cache.get(absence_key)
                    if (
                        not force_refresh
                        and cached_absences
                        and now - cached_absences[0] < ABSENCE_TTL
                    ):
                        self.send_json(200, {"absences": cached_absences[1]})
                        return
                absences = get_absences(student_number, password)
                self._save_browser_session(student_number, password)
                cache_put(absence_cache, absence_key, absences, ABSENCE_TTL)
                self.send_json(200, {"absences": absences})
                return

            session, session_lock, gpu_profile = get_session(student_number, password)
            self._save_browser_session(student_number, password, gpu_profile=gpu_profile)
            events = get_schedule(
                session,
                session_lock,
                student_number,
                password,
                year,
                week,
                force_refresh,
            )
            self.send_json(200, {"events": events, "profile": gpu_profile})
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


def cache_put(cache, key, value, ttl, max_entries=128):
    now = time.monotonic()
    with session_cache_lock:
        expired = [cache_key for cache_key, entry in cache.items() if now - entry[0] >= ttl]
        for cache_key in expired:
            cache.pop(cache_key, None)
        if key not in cache and len(cache) >= max_entries:
            cache.pop(next(iter(cache)))
        cache[key] = (now, value)




if __name__ == "__main__":
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    os.chdir(project_root)
    host = os.environ.get("SATELLYS_HOST", "0.0.0.0")
    port = int(os.environ.get("SATELLYS_PORT", "8000"))
    persistent_store.purge_expired_homework()
    threading.Thread(target=homework_expiry_worker, args=(persistent_store,), daemon=True).start()
    server = ThreadingHTTPServer((host, port), SatellysHandler)
    print(
        "Satellys disponible sur "
        f"http://localhost:{port}/app/frontend/index.html "
        f"(écoute : {host}:{port})"
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du serveur.")
        server.server_close()
