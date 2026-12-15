import json
import base64
import hashlib
import ipaddress
import hmac
import os
import re
import secrets
import quopri
import sqlite3
import threading
import time
import tempfile
from contextlib import contextmanager
from datetime import datetime, timedelta
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from pathlib import Path
from zoneinfo import ZoneInfo
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup
from cryptography.fernet import Fernet, InvalidToken


BASE_URL = "https://www.gpu-lr.fr/"
LOGIN_URL = BASE_URL + "sat/index.php"
POST_URL = BASE_URL + "sat/index.php?page_param=accueilsatellys.php"
EDT_URL = BASE_URL + "gpu/index.php"
ICAL_URL = BASE_URL + "gpu/gpu2vcs.php"
CALYPSO_URL = "https://iut-notes.calypso.univ-lr.fr"
SESSION_TTL = 600
BROWSER_SESSION_TTL = 30 * 24 * 60 * 60
BROWSER_SESSION_COOKIE = "__Host-satellys_session"
MAX_BROWSER_SESSIONS = 2048
PARIS_TIME = ZoneInfo("Europe/Paris")
SCHEDULE_TTL = 300
ABSENCE_TTL = 300
NOTES_TTL = 300
MAX_REQUEST_BYTES = 1024 * 1024
ABSENCE_SCHEMA_VERSION = 2
session_cache = {}
schedule_cache = {}
absence_cache = {}
notes_cache = {}
session_cache_lock = threading.Lock()
COURSE_NAMES = {
    "SYS1": "Systèmes d'exploitation",
    "DEV1": "Initiation au développement",
    "BD1": "Introduction aux bases de données",
    "WEB1": "Développement d'interfaces web",
    "GPO1": "Gestion de projet et des organisations",
    "ECO1": "Économie",
    "MD1": "Mathématiques discrètes",
    "COM1": "Communication",
    "ANG1": "Anglais",
    "SAE1.5": "Recueil de besoins",
    "SAE1.3": "Installation d'un poste pour le développement",
    "ACCOMP": "Accompagnement",
}


def default_state_directory():
    if os.name == "nt":
        return os.path.join(tempfile.gettempdir(), "satellys")
    return "/var/lib/satellys"


class PersistentStore:
    """Encrypted, on-disk browser sessions and per-student homework.

    The browser only receives an opaque, HttpOnly cookie. Passwords required by
    Satellys and Calypso are encrypted at rest with a key outside the Git
    checkout, so application updates and reboots do not end active sessions.
    """

    def __init__(self, state_directory):
        self.directory = Path(state_directory)
        self.database_path = self.directory / "satellys.sqlite3"
        self.key_path = self.directory / "session.key"
        self.lock = threading.RLock()
        self.directory.mkdir(parents=True, exist_ok=True)
        try:
            os.chmod(self.directory, 0o700)
        except OSError:
            pass
        self.key = self._load_or_create_key()
        self.fernet = Fernet(self.key)
        self._initialize()

    def _load_or_create_key(self):
        try:
            key = self.key_path.read_bytes().strip()
        except FileNotFoundError:
            key = Fernet.generate_key()
            try:
                descriptor = os.open(str(self.key_path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            except FileExistsError:
                key = self.key_path.read_bytes().strip()
            else:
                with os.fdopen(descriptor, "wb") as key_file:
                    key_file.write(key)
        try:
            os.chmod(self.key_path, 0o600)
        except OSError:
            pass
        # Constructing Fernet here validates a pre-existing key before use.
        Fernet(key)
        return key

    def _connect(self):
        connection = sqlite3.connect(str(self.database_path), timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    @contextmanager
    def _connection(self):
        connection = self._connect()
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def _initialize(self):
        with self._connection() as connection:
            connection.executescript(
                """
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS browser_sessions (
                    token_hash TEXT PRIMARY KEY,
                    encrypted_state BLOB NOT NULL,
                    expires_at INTEGER NOT NULL,
                    updated_at INTEGER NOT NULL
                );
                CREATE INDEX IF NOT EXISTS browser_sessions_expiry
                    ON browser_sessions(expires_at);
                CREATE TABLE IF NOT EXISTS homework (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    owner_hash TEXT NOT NULL,
                    title TEXT NOT NULL,
                    course TEXT NOT NULL DEFAULT '',
                    due_date TEXT NOT NULL DEFAULT '',
                    notes TEXT NOT NULL DEFAULT '',
                    completed INTEGER NOT NULL DEFAULT 0,
                    created_at INTEGER NOT NULL
                );
                CREATE INDEX IF NOT EXISTS homework_owner_due
                    ON homework(owner_hash, completed, due_date, created_at);
                CREATE TABLE IF NOT EXISTS course_marks (
                    owner_hash TEXT NOT NULL,
                    course_key TEXT NOT NULL,
                    is_ds INTEGER NOT NULL DEFAULT 1,
                    updated_at INTEGER NOT NULL,
                    PRIMARY KEY (owner_hash, course_key)
                );
                """
            )

    @staticmethod
    def _token_hash(token):
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    def owner_hash(self, student_number):
        return hmac.new(self.key, student_number.encode("utf-8"), hashlib.sha256).hexdigest()

    def load_session(self, token):
        token_hash = self._token_hash(token)
        now = int(time.time())
        with self.lock, self._connection() as connection:
            row = connection.execute(
                "SELECT encrypted_state, expires_at FROM browser_sessions WHERE token_hash = ?",
                (token_hash,),
            ).fetchone()
            if not row:
                return {}
            if row["expires_at"] <= now:
                connection.execute("DELETE FROM browser_sessions WHERE token_hash = ?", (token_hash,))
                return {}
            try:
                state = json.loads(self.fernet.decrypt(row["encrypted_state"]).decode("utf-8"))
            except (InvalidToken, UnicodeDecodeError, json.JSONDecodeError):
                connection.execute("DELETE FROM browser_sessions WHERE token_hash = ?", (token_hash,))
                return {}
        return state if isinstance(state, dict) else {}

    def save_session(self, token, state, expires_at):
        token_hash = self._token_hash(token)
        now = int(time.time())
        encrypted_state = self.fernet.encrypt(
            json.dumps(state, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        )
        with self.lock, self._connection() as connection:
            connection.execute("DELETE FROM browser_sessions WHERE expires_at <= ?", (now,))
            connection.execute(
                """
                INSERT INTO browser_sessions(token_hash, encrypted_state, expires_at, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(token_hash) DO UPDATE SET
                    encrypted_state = excluded.encrypted_state,
                    expires_at = excluded.expires_at,
                    updated_at = excluded.updated_at
                """,
                (token_hash, encrypted_state, expires_at, now),
            )
            connection.execute(
                """
                DELETE FROM browser_sessions
                WHERE token_hash IN (
                    SELECT token_hash FROM browser_sessions
                    ORDER BY updated_at DESC
                    LIMIT -1 OFFSET ?
                )
                """,
                (MAX_BROWSER_SESSIONS,),
            )

    def delete_session(self, token):
        if not token:
            return
        with self.lock, self._connection() as connection:
            connection.execute("DELETE FROM browser_sessions WHERE token_hash = ?", (self._token_hash(token),))

    def homework_list(self, owner_hash):
        self.purge_expired_homework()
        with self.lock, self._connection() as connection:
            rows = connection.execute(
                """
                SELECT id, title, course, due_date, notes, completed, created_at
                FROM homework
                WHERE owner_hash = ?
                ORDER BY completed ASC,
                    CASE WHEN due_date = '' THEN 1 ELSE 0 END,
                    due_date ASC, created_at DESC
                """,
                (owner_hash,),
            ).fetchall()
        return [
            {
                "id": row["id"],
                "title": row["title"],
                "course": row["course"],
                "dueDate": row["due_date"],
                "notes": row["notes"],
                "completed": bool(row["completed"]),
            }
            for row in rows
        ]

    def homework_add(self, owner_hash, title, course, due_date, notes):
        self.purge_expired_homework()
        with self.lock, self._connection() as connection:
            connection.execute(
                """
                INSERT INTO homework(owner_hash, title, course, due_date, notes, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (owner_hash, title, course, due_date, notes, int(time.time())),
            )

    def homework_complete(self, owner_hash, homework_id, completed):
        with self.lock, self._connection() as connection:
            connection.execute(
                "UPDATE homework SET completed = ? WHERE id = ? AND owner_hash = ?",
                (1 if completed else 0, homework_id, owner_hash),
            )

    def homework_delete(self, owner_hash, homework_id):
        with self.lock, self._connection() as connection:
            connection.execute("DELETE FROM homework WHERE id = ? AND owner_hash = ?", (homework_id, owner_hash))

    def purge_expired_homework(self, today=None):
        today = today or datetime.now(PARIS_TIME).date().isoformat()
        with self.lock, self._connection() as connection:
            cursor = connection.execute(
                "DELETE FROM homework WHERE due_date <> '' AND due_date < ?",
                (today,),
            )
            return cursor.rowcount

    def course_marks(self, owner_hash):
        with self.lock, self._connection() as connection:
            rows = connection.execute(
                "SELECT course_key, is_ds FROM course_marks WHERE owner_hash = ?",
                (owner_hash,),
            ).fetchall()
        return [{"courseKey": row["course_key"], "isDs": bool(row["is_ds"])} for row in rows]

    def set_course_mark(self, owner_hash, course_key, is_ds):
        with self.lock, self._connection() as connection:
            if is_ds:
                connection.execute(
                    """
                    INSERT INTO course_marks(owner_hash, course_key, is_ds, updated_at)
                    VALUES (?, ?, 1, ?)
                    ON CONFLICT(owner_hash, course_key) DO UPDATE SET is_ds = 1, updated_at = excluded.updated_at
                    """,
                    (owner_hash, course_key, int(time.time())),
                )
            else:
                connection.execute(
                    "DELETE FROM course_marks WHERE owner_hash = ? AND course_key = ?",
                    (owner_hash, course_key),
                )


persistent_store = PersistentStore(os.environ.get("SATELLYS_STATE_DIR", default_state_directory()))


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
            password_fingerprint = hashlib.sha256(password.encode("utf-8")).digest()
            schedule_key = (student_number, password_fingerprint, year, week)
            now = time.monotonic()
            with session_cache_lock:
                cached_schedule = schedule_cache.get(schedule_key)
                if cached_schedule and now - cached_schedule[0] < SCHEDULE_TTL and not force_refresh:
                    self.send_json(200, {"events": cached_schedule[1], "profile": gpu_profile})
                    return

            with session_lock:
                calendar = session.get(
                    ICAL_URL,
                    params={
                        "semaine": week,
                        "prof_etu": "ETU",
                        "etudiant": student_number,
                    },
                    timeout=(5, 10),
                )
                calendar.raise_for_status()

            events = parse_ical(calendar.content)
            cache_put(schedule_cache, schedule_key, events, SCHEDULE_TTL)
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


def get_session(student_number, password):
    cache_key = (student_number, hashlib.sha256(password.encode("utf-8")).digest())
    now = time.monotonic()
    with session_cache_lock:
        expired = [key for key, value in session_cache.items() if now - value[0] >= SESSION_TTL]
        for key in expired:
            session_cache.pop(key)[1].close()
        cached = session_cache.get(cache_key)
        if cached and now - cached[0] < SESSION_TTL:
            return cached[1], cached[2], cached[3]

    session = requests.Session()
    payload = {
        "util": student_number,
        "acct_pass": password,
        "modeconnect": "connect",
    }
    login_response = session.post(POST_URL, data=payload, timeout=(5, 15))
    login_response.raise_for_status()
    login_soup = BeautifulSoup(login_response.text, "html.parser")
    login_form = login_soup.find("input", {"name": "acct_pass"})
    if "sat/index.php" in login_response.url and login_form is not None:
        raise RuntimeError("Identifiant ou mot de passe Satellys invalide.")

    page_response = session.get(
        EDT_URL,
        params={"page_param": "fpetudiant.php"},
        timeout=(5, 15),
    )
    page_response.raise_for_status()
    page_soup = BeautifulSoup(page_response.text, "html.parser")
    if page_soup.find("input", {"name": "acct_pass"}) is not None:
        raise RuntimeError("La connexion Satellys a expiré ou a été refusée.")
    with session_cache_lock:
        if cache_key not in session_cache and len(session_cache) >= 64:
            oldest_key = next(iter(session_cache))
            session_cache.pop(oldest_key)[1].close()
        profile = parse_gpu_profile(page_response.text)
        session_cache[cache_key] = (now, session, threading.Lock(), profile)
        return session, session_cache[cache_key][2], profile


def parse_gpu_profile(html):
    """Extract the student name and tutorial group exposed by GPU when present."""
    soup = BeautifulSoup(html, "html.parser")

    def clean(value):
        return re.sub(r"\s+", " ", str(value or "")).strip(" :-–—")

    def acceptable(value, maximum=80):
        value = clean(value)
        return value if 1 < len(value) <= maximum else ""

    profile = {"name": "", "studentClass": ""}
    visible_text = clean(soup.get_text(" ", strip=True))

    # GPU identifies the current student and groups in a compact block such as:
    # "237624 DEMARCHE Mathis" and "PromoS1 - S1_C - S1_C2".
    gpu_student = soup.find("input", {"name": "etudiant"})
    if gpu_student:
        student_container = gpu_student.parent
        student_text = clean(student_container.get_text(" ", strip=True)) if student_container else ""
        name_match = re.search(
            r"\b\d{4,}\s+([A-ZÀ-ÖØ-Ý][A-ZÀ-ÖØ-Ý'’\-]+\s+[A-ZÀ-ÖØ-Ý][A-Za-zÀ-ÖØ-öø-ÿ'’\-]+)\b",
            student_text,
        )
        if name_match:
            profile["name"] = acceptable(name_match.group(1))

    group_text_match = re.search(r"\binscrit\s+dans\s+les\s+groupes?\b[^:]*:\s*(.+)", visible_text, re.IGNORECASE)
    if group_text_match:
        group_codes = re.findall(r"\bS\d+_([A-Z]+\d*)\b", group_text_match.group(1), re.IGNORECASE)
        numbered_groups = [code.upper() for code in group_codes if re.search(r"\d", code)]
        if numbered_groups:
            profile["studentClass"] = numbered_groups[-1]

    selectors = (
        "[name*='classe' i]", "[id*='classe' i]", "[name*='groupe' i]", "[id*='groupe' i]",
        "[class*='classe' i]", "[class*='groupe' i]",
    )
    if not profile["studentClass"]:
        for selector in selectors:
            for element in soup.select(selector):
                value = acceptable(element.get("value") or element.get("data-value") or element.get_text(" ", strip=True), 40)
                if value and not re.search(r"^(classe|groupe|promotion)$", value, re.IGNORECASE):
                    profile["studentClass"] = value
                    break
            if profile["studentClass"]:
                break

    if not profile["studentClass"]:
        class_match = re.search(
            r"\b(?:classe|groupes?(?:\s+(?:TD|TP))?|promotion|promo)\s*(?:[:=\-]|est)\s*([A-Z]{1,5}\d{1,4}[A-Z]?)\b",
            visible_text,
            re.IGNORECASE,
        )
        if class_match:
            candidate = acceptable(class_match.group(1), 40)
            if candidate:
                profile["studentClass"] = candidate

    name_selectors = (
        "[name='nomprenom' i]", "[id='nomprenom' i]", "[name='studentname' i]",
        ".nom", ".student-name", "[data-student-name]",
    )
    if not profile["name"]:
        for selector in name_selectors:
            for element in soup.select(selector):
                value = acceptable(element.get("value") or element.get("data-value") or element.get_text(" ", strip=True))
                if value and not re.search(r"^(nom|prénom|étudiant)$", value, re.IGNORECASE):
                    profile["name"] = value
                    break
            if profile["name"]:
                break

    if not profile["name"]:
        name_match = re.search(
            r"\b(?:bonjour|bienvenue|étudiant(?:e)?|nom(?:\s+de\s+l['’]étudiant)?)\s*[:,-]?\s*([A-ZÀ-ÖØ-Ý][A-Za-zÀ-ÖØ-öø-ÿ'’\-]+(?:\s+[A-ZÀ-ÖØ-Ý][A-Za-zÀ-ÖØ-öø-ÿ'’\-]+){1,3})",
            visible_text,
            re.IGNORECASE,
        )
        if name_match:
            profile["name"] = acceptable(name_match.group(1))

    return {key: value for key, value in profile.items() if value}


def cache_put(cache, key, value, ttl, max_entries=128):
    now = time.monotonic()
    with session_cache_lock:
        expired = [cache_key for cache_key, entry in cache.items() if now - entry[0] >= ttl]
        for cache_key in expired:
            cache.pop(cache_key, None)
        if key not in cache and len(cache) >= max_entries:
            cache.pop(next(iter(cache)))
        cache[key] = (now, value)


def homework_expiry_worker(store):
    """Remove dated homework at midnight Europe/Paris, with request-time fallback."""
    while True:
        now = datetime.now(PARIS_TIME)
        next_day = now.date() + timedelta(days=1)
        midnight = datetime.combine(next_day, datetime.min.time(), tzinfo=PARIS_TIME)
        delay = max(1, (midnight - now).total_seconds() + 1)
        time.sleep(delay)
        try:
            store.purge_expired_homework()
        except (OSError, sqlite3.Error):
            # The next API read also purges expired rows, so a transient DB
            # issue does not prevent them from being removed later.
            continue


def get_absences(student_number, password):
    session, session_lock, _ = get_session(student_number, password)
    with session_lock:
        page = session.get(
            EDT_URL,
            params={"page_param": "fpetudiant.php"},
            timeout=(5, 10),
        )
        page.raise_for_status()
        soup = BeautifulSoup(page.text, "html.parser")
        form = soup.find("form", {"name": "entryform"})
        if form is None:
            raise RuntimeError("Formulaire des absences introuvable.")
        payload = {
            field.get("name"): field.get("value", "")
            for field in form.find_all("input")
            if field.get("name")
        }
        payload.update(onglet_actif="2", mode="select", etudiant=student_number)
        absence_page = session.post(
            f"{BASE_URL}gpu/index.php?page_param=fpetudiant.php",
            data=payload,
            timeout=(5, 10),
        )
        absence_page.raise_for_status()
    return parse_absences(absence_page.text)


def get_notes(username, password, selected_semester_id=""):
    if not username or not password:
        return {"authenticated": False, "message": "Identifiants Calypso obligatoires."}

    session = requests.Session()
    login_page = session.get(
        f"{CALYPSO_URL}/services/doAuth.php",
        timeout=(5, 15),
    )
    login_page.raise_for_status()
    form = BeautifulSoup(login_page.text, "html.parser").find("form")
    if form is None or not form.get("action"):
        raise RuntimeError("Formulaire CAS Calypso introuvable.")
    payload = {
        field.get("name"): field.get("value", "")
        for field in form.find_all("input")
        if field.get("name")
    }
    payload.update(username=username, password=password)
    authenticated_page = session.post(
        form["action"],
        data=payload,
        allow_redirects=True,
        timeout=(5, 15),
    )
    authenticated_page.raise_for_status()
    if "authentification.univ-lr.fr" in authenticated_page.url:
        return {
            "authenticated": False,
            "message": "Connexion Calypso refusée : identifiant ou mot de passe invalide.",
        }
    data = calypso_data(session, "dataPremièreConnexion")
    if data.get("redirect") or data.get("erreur"):
        return {
            "authenticated": False,
            "message": "Identifiant ou mot de passe Calypso invalide.",
        }

    semesters = data.get("semestres", [])
    available_semester_ids = {
        str(semester.get("formsemestre_id"))
        for semester in semesters
        if isinstance(semester, dict) and semester.get("formsemestre_id") is not None
    }
    requested_id = str(selected_semester_id or "").strip()
    semester_id = requested_id if requested_id in available_semester_ids else ""
    if not semester_id and semesters:
        semester_id = str(semesters[-1].get("formsemestre_id") or "")
    report = None
    if semester_id:
        report = calypso_data(session, f"relevéEtudiant&semestre={quote(semester_id, safe='')}")
    report_view = build_notes_view(report)
    if report_view is not None:
        report_view["student_avatar"] = get_calypso_avatar(session)
    return {
        "authenticated": True,
        "semesters": semesters,
        "selected_semester_id": semester_id,
        "report": report_view,
        "diagnostic": {
            "semesters_count": len(semesters),
            "report_received": report_view is not None,
            "data_keys": sorted(data.keys()),
            "report_keys": sorted(report.keys()) if isinstance(report, dict) else [],
        },
    }


def calypso_data(session, query):
    response = session.post(
        f"{CALYPSO_URL}/services/data.php?q={quote(query, safe='=&')}",
        headers={"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"},
        timeout=(5, 15),
    )
    response.raise_for_status()
    content_type = response.headers.get("Content-Type", "").lower()
    if "json" not in content_type:
        if "authentification.univ-lr.fr" in response.url:
            raise RuntimeError(
                "La session Calypso a expiré. Reconnecte-toi avec tes identifiants universitaires."
            )
        raise RuntimeError(
            f"Calypso a renvoyé une réponse HTML au lieu de JSON (HTTP {response.status_code})."
        )
    try:
        return response.json()
    except ValueError as error:
        raise RuntimeError("Réponse JSON Calypso invalide.") from error


def get_calypso_avatar(session):
    response = session.get(
        f"{CALYPSO_URL}/services/data.php",
        params={"q": "getStudentPic"},
        timeout=(5, 15),
    )
    if not response.ok or not response.headers.get("Content-Type", "").lower().startswith("image/"):
        return ""
    content_type = response.headers["Content-Type"].split(";", 1)[0]
    return f"data:{content_type};base64,{base64.b64encode(response.content).decode('ascii')}"


def build_notes_view(report):
    if not isinstance(report, dict) or "relevé" not in report:
        return None
    releve = report["relevé"]
    raw_ues = releve.get("ues") or {}
    if not isinstance(raw_ues, dict):
        raw_ues = {}

    def normalize_alias(value):
        if value is None or isinstance(value, (dict, list, tuple)):
            return ""
        return str(value).strip().casefold()

    def aliases(value):
        if isinstance(value, dict):
            found = set()
            for key in ("code", "code_ue", "ue_code", "id", "ue_id", "id_ue", "formsemestre_ue_id", "id_formsemestre_ue", "acronyme", "numero", "titre", "title", "resource_id", "module_id"):
                if key in value:
                    alias = normalize_alias(value.get(key))
                    if alias:
                        found.add(alias)
            return found
        if isinstance(value, (list, tuple, set)):
            found = set()
            for child in value:
                found.update(aliases(child))
            return found
        alias = normalize_alias(value)
        return {alias} if alias else set()

    ue_aliases = {}
    ues = []
    for code, raw_item in raw_ues.items():
        item = raw_item if isinstance(raw_item, dict) else {}
        ue_identity = {normalize_alias(code)} | aliases(item)
        ue_identity.discard("")
        for alias in ue_identity:
            ue_aliases[alias] = str(code)
        ects = item.get("ECTS") or item.get("ects") or {}
        if not isinstance(ects, dict):
            ects = {}
        raw_average = item.get("moyenne")
        average = raw_average.get("value") if isinstance(raw_average, dict) else raw_average
        module_summaries = {}
        for group_name in ("ressources", "saes"):
            raw_modules = item.get(group_name) or {}
            if not isinstance(raw_modules, dict):
                continue
            for module_code, raw_summary in raw_modules.items():
                summary = raw_summary if isinstance(raw_summary, dict) else {}
                module_average = summary.get("moyenne")
                if isinstance(module_average, dict):
                    module_average = module_average.get("value")
                module_summaries[normalize_alias(module_code)] = {
                    "average": module_average,
                    "coefficient": summary.get("coef"),
                }
        raw_rank = item.get("rang") or item.get("rank")
        if isinstance(raw_rank, dict):
            ue_rank = raw_rank.get("value", raw_rank.get("rang"))
            ue_rank_total = raw_rank.get("total")
        elif raw_rank not in (None, ""):
            ue_rank = raw_rank
            ue_rank_total = None
        elif isinstance(raw_average, dict):
            ue_rank = raw_average.get("rang")
            ue_rank_total = raw_average.get("total")
        else:
            ue_rank = None
            ue_rank_total = None
        raw_bonus = item.get("bonus") or item.get("bonus_malus") or 0
        raw_malus = item.get("malus") or 0
        if isinstance(raw_bonus, dict):
            raw_bonus = raw_bonus.get("value", raw_bonus.get("bonus", 0))
        if isinstance(raw_malus, dict):
            raw_malus = raw_malus.get("value", raw_malus.get("malus", 0))
        ues.append({
            "code": str(code),
            "title": item.get("titre") or item.get("title") or str(code),
            "average": average,
            "average_source": "calypso" if parse_grade(average) is not None else "estimated",
            "rank": ue_rank,
            "rank_total": ue_rank_total,
            "bonus": raw_bonus,
            "malus": raw_malus,
            "coefficient": next((item.get(key) for key in ("coefficient", "coef", "poids") if isinstance(item.get(key), (int, float, str)) and item.get(key) not in (None, "")), None),
            "ects": ects.get("acquis", ects.get("acquired")),
            "ects_total": ects.get("total"),
            "subjects": [],
            "_module_summaries": module_summaries,
            "_raw": item,
        })

    subjects = []
    evaluation_count = 0
    for group_name in ("ressources", "saes"):
        raw_subjects = releve.get(group_name) or {}
        if not isinstance(raw_subjects, dict):
            continue
        for code, raw_item in raw_subjects.items():
            item = raw_item if isinstance(raw_item, dict) else {}
            raw_evaluations = item.get("evaluations") or []
            if not isinstance(raw_evaluations, list):
                raw_evaluations = []
            evaluations = []
            weighted_points = 0.0
            graded_coefficient = 0.0
            related_ue_codes = set()
            subject_ue_coefficients = {}
            ue_weighted_points = {}
            ue_graded_coefficients = {}
            for raw_evaluation in raw_evaluations:
                evaluation = raw_evaluation if isinstance(raw_evaluation, dict) else {}
                note = evaluation.get("note") or {}
                if not isinstance(note, dict):
                    note = {"value": note}
                value = note.get("value")
                coefficient = evaluation.get("coef")
                evaluation_weights = evaluation.get("poids") or {}
                try:
                    numeric_coefficient = float(str(coefficient if coefficient not in (None, "") else "1").replace(",", "."))
                except (TypeError, ValueError):
                    numeric_coefficient = 1.0
                if isinstance(evaluation_weights, dict):
                    for raw_ue_code, raw_weight in evaluation_weights.items():
                        weight = parse_grade(raw_weight)
                        ue_code = ue_aliases.get(normalize_alias(raw_ue_code))
                        if ue_code and weight is not None and weight > 0:
                            related_ue_codes.add(ue_code)
                            ue_coefficient = max(numeric_coefficient, 0) * weight
                            subject_ue_coefficients[ue_code] = subject_ue_coefficients.get(ue_code, 0.0) + ue_coefficient
                            grade = parse_grade(value)
                            if grade is not None and ue_coefficient > 0:
                                ue_weighted_points[ue_code] = ue_weighted_points.get(ue_code, 0.0) + grade * ue_coefficient
                                ue_graded_coefficients[ue_code] = ue_graded_coefficients.get(ue_code, 0.0) + ue_coefficient
                grade = parse_grade(value)
                if grade is not None and numeric_coefficient > 0:
                    weighted_points += grade * numeric_coefficient
                    graded_coefficient += numeric_coefficient
                evaluations.append({
                    "description": evaluation.get("description") or evaluation.get("titre") or "Évaluation",
                    "value": value,
                    "coefficient": coefficient,
                    "date": evaluation.get("date") or evaluation.get("date_debut") or "",
                })
            evaluation_count += len(evaluations)
            estimated_average = f"{weighted_points / graded_coefficient:.2f}" if graded_coefficient else None
            raw_official_average = item.get("moyenne")
            if isinstance(raw_official_average, dict):
                raw_official_average = raw_official_average.get("value")
            official_average = raw_official_average if parse_grade(raw_official_average) is not None else None
            average = official_average if official_average is not None else estimated_average

            relation_aliases = set()
            for relation_key in ("ue_code", "code_ue", "ue_id", "id_ue", "formsemestre_ue_id", "id_formsemestre_ue", "unite_enseignement", "unite", "ue"):
                if relation_key in item:
                    relation_aliases.update(aliases(item[relation_key]))
            related_ue_codes.update(ue_aliases[alias] for alias in relation_aliases if alias in ue_aliases)
            subject_identity = {normalize_alias(code)} | aliases(item)
            subject_identity.discard("")
            for ue in ues:
                reverse_links = set()
                for relation_key in ("ressources", "resource_ids", "saes", "sae", "subjects", "modules", "matieres", "matières", "elements"):
                    if relation_key in ue["_raw"]:
                        reverse_links.update(aliases(ue["_raw"][relation_key]))
                if subject_identity & reverse_links:
                    related_ue_codes.add(ue["code"])
            official_ue_summaries = {}
            for ue in ues:
                for module_alias, summary in ue["_module_summaries"].items():
                    if module_alias in subject_identity:
                        related_ue_codes.add(ue["code"])
                        official_ue_summaries[ue["code"]] = summary
            linked_ue_codes = [ue["code"] for ue in ues if ue["code"] in related_ue_codes]
            ue_coefficients = {}
            ue_averages = {}
            ue_average_sources = {}
            for ue_code in linked_ue_codes:
                summary = official_ue_summaries.get(ue_code) or {}
                coefficient = parse_grade(summary.get("coefficient"))
                if coefficient is not None and coefficient > 0:
                    ue_coefficients[ue_code] = f"{coefficient:g}"
                elif subject_ue_coefficients.get(ue_code, 0) > 0:
                    ue_coefficients[ue_code] = f"{subject_ue_coefficients[ue_code]:g}"
                summary_average = summary.get("average")
                if parse_grade(summary_average) is not None:
                    ue_averages[ue_code] = str(summary_average)
                    ue_average_sources[ue_code] = "calypso"
                elif ue_graded_coefficients.get(ue_code, 0) > 0:
                    ue_averages[ue_code] = f"{ue_weighted_points[ue_code] / ue_graded_coefficients[ue_code]:.2f}"
                    ue_average_sources[ue_code] = "estimated"
            subject = {
                "code": str(code),
                "title": item.get("titre") or item.get("title") or str(code),
                "category": "SAÉ" if group_name == "saes" else "Ressource",
                "average": average,
                "official_average": official_average,
                "estimated_average": estimated_average,
                "average_source": "calypso" if official_average is not None else "estimated",
                "graded_coefficient": f"{graded_coefficient:g}" if graded_coefficient else None,
                "weighted_points": f"{weighted_points:.6f}" if graded_coefficient else "0",
                "graded_evaluations_count": sum(1 for evaluation in evaluations if parse_grade(evaluation["value"]) is not None),
                "evaluations": evaluations,
                "ue_codes": linked_ue_codes,
                "ue_coefficients": ue_coefficients,
                "ue_averages": ue_averages,
                "ue_average_sources": ue_average_sources,
                "ue_code": linked_ue_codes[0] if len(linked_ue_codes) == 1 else None,
            }
            subjects.append(subject)
            for ue in ues:
                if ue["code"] in linked_ue_codes:
                    ue["subjects"].append(subject)

    for ue in ues:
        if parse_grade(ue["average"]) is None:
            ue_subjects = [subject for subject in ue["subjects"] if parse_grade(subject.get("ue_averages", {}).get(ue["code"])) is not None]
            ue["average"] = weighted_average(
                (subject["ue_averages"][ue["code"]], subject.get("ue_coefficients", {}).get(ue["code"]))
                for subject in ue_subjects
            )
            if ue_subjects and all(subject.get("ue_average_sources", {}).get(ue["code"]) == "calypso" for subject in ue_subjects):
                ue["average_source"] = "calypso"
        ue.pop("_raw", None)
        ue.pop("_module_summaries", None)
    semester = releve.get("semestre") or {}
    graded_ues = [ue for ue in ues if parse_grade(ue["average"]) is not None]
    missing_ues = [ue for ue in ues if parse_grade(ue["average"]) is None]
    below_8_ues = [ue for ue in graded_ues if parse_grade(ue["average"]) < 8]
    compensable_ues = [ue for ue in graded_ues if 8 <= parse_grade(ue["average"]) < 10]
    estimated_average = weighted_average((ue["average"], ue["ects_total"] or 1) for ue in graded_ues)
    official_average = (semester.get("notes") or {}).get("value")
    progression_status = "not_met" if below_8_ues or len(compensable_ues) > 2 else "pending" if missing_ues else "met"
    rank = semester.get("rang") or {}
    acquired_values = [parse_grade(ue["ects"]) for ue in ues if ue.get("ects") not in (None, "")]
    total_values = [parse_grade(ue["ects_total"]) for ue in ues if ue.get("ects_total") not in (None, "")]
    ects_acquired = sum(value for value in acquired_values if value is not None) if acquired_values else None
    ects_total = sum(value for value in total_values if value is not None) if total_values else None
    return {
        "date": releve.get("date"),
        "published": releve.get("publie"),
        "formation": (releve.get("formation") or {}).get("titre"),
        "student_name": (releve.get("etudiant") or {}).get("nomprenom"),
        "student_photo_url": (releve.get("etudiant") or {}).get("photo_url"),
        "general_average": estimated_average,
        "estimated_average": estimated_average,
        "official_average": official_average,
        "graded_ue_count": len(graded_ues),
        "rank": rank.get("value"),
        "rank_total": rank.get("total"),
        "progression_status": progression_status,
        "failed_ues": [ue["code"] for ue in below_8_ues] + ([ue["code"] for ue in compensable_ues] if len(compensable_ues) > 2 else []),
        "below_8_ues": [ue["code"] for ue in below_8_ues],
        "compensable_ues": [ue["code"] for ue in compensable_ues],
        "compensation_limit": 2,
        "missing_ues": [ue["code"] for ue in missing_ues],
        "ects_acquired": f"{ects_acquired:g}" if ects_acquired is not None else None,
        "ects_total": f"{ects_total:g}" if ects_total is not None else None,
        "evaluations_count": evaluation_count,
        "subjects": subjects,
        "unassigned_subjects": [subject["code"] for subject in subjects if not subject["ue_codes"]],
        "ues": ues,
    }

def parse_grade(value):
    if value in (None, "", "~"):
        return None
    try:
        return float(str(value).replace(",", "."))
    except ValueError:
        return None


def weighted_average(values):
    total = 0.0
    weights = 0.0
    for value, weight in values:
        grade = parse_grade(value)
        if grade is None:
            continue
        try:
            numeric_weight = float(str(weight or "1").replace(",", "."))
        except ValueError:
            numeric_weight = 1.0
        if numeric_weight <= 0:
            continue
        total += grade * numeric_weight
        weights += numeric_weight
    return f"{total / weights:.2f}" if weights else None


def parse_absences(html):
    soup = BeautifulSoup(html, "html.parser")
    details = []
    detail_date_pattern = re.compile(r"^\d{2}-\d{2}-\d{4}$")
    for row in soup.find_all("tr"):
        cells = [cell.get_text(" ", strip=True) for cell in row.find_all("td")]
        if len(cells) < 5 or not detail_date_pattern.match(cells[0]):
            continue
        times = extract_times(cells[1])
        if times:
            module = cells[3]
            details.append({
                "date": normalize_date(cells[0]),
                "start": normalize_satellys_time(times[0]),
                "end": normalize_satellys_time(times[1]),
                "type_cours": cells[2],
                "module": module,
                "ue": extract_ue(module),
                "cours": extract_course_name(module),
                "enseignant": cells[4],
            })

    absences = []
    date_pattern = re.compile(r"^\d{2}-\d{2}-\d{4}\s+\d{1,2}h\d{2}$")
    for row in soup.find_all("tr"):
        cells = [cell.get_text(" ", strip=True) for cell in row.find_all("td")]
        if len(cells) < 7 or not date_pattern.match(cells[0]):
            continue
        start_raw = extract_datetime_time(cells[0])
        end_raw = extract_datetime_time(cells[1])
        if not start_raw or not end_raw:
            continue
        start_time = normalize_satellys_time(start_raw)
        end_time = normalize_satellys_time(end_raw)
        date_key = normalize_date(cells[0][:10])
        detail = next(
            (
                item for item in details
                if item["date"] == date_key
                and item["start"] == start_time
                and item["end"] == end_time
            ),
            {},
        )
        absences.append({
                "debut": cells[0],
                "fin": cells[1],
                "date": format_absence_date(cells[0]),
                "heure_debut": start_time,
                "heure_fin": end_time,
                "duree": format_duration(start_time, end_time),
                "type_cours": detail.get("type_cours", ""),
                "module": detail.get("module", ""),
                "ue": detail.get("ue", ""),
                "cours": detail.get("cours", ""),
                "enseignant": detail.get("enseignant", ""),
                "absence": cells[2] == "X",
                "retard": cells[3] == "X",
                "justifiee": cells[4] == "X",
                "motif": cells[6] or "",
            })
    return absences


def extract_ue(module):
    match = re.search(r"\bUE\s*([A-Z0-9][A-Z0-9._ -]*)", module, re.IGNORECASE)
    if not match:
        return ""
    value = re.sub(r"\s+", " ", match.group(1)).strip(" -")
    return f"UE {value}" if value else ""


def extract_course_name(module):
    normalized = module.upper()
    for code, name in COURSE_NAMES.items():
        if re.search(rf"\b{re.escape(code)}\b", normalized):
            return name
    value = re.sub(r"^\s*UE\s*(?:S\d+\s*)?", "", module, flags=re.IGNORECASE)
    return value.strip(" -") or module


def extract_times(value):
    matches = re.findall(r"\b(\d{1,2})\s*h\s*(\d{2})\b", value, re.IGNORECASE)
    if len(matches) < 2:
        return None
    return (f"{int(matches[0][0]):02d}h{matches[0][1]}", f"{int(matches[1][0]):02d}h{matches[1][1]}")


def normalize_date(value):
    return re.sub(r"\s+", " ", value).strip()


def extract_datetime_time(value):
    match = re.search(r"\b\d{1,2}\s*h\s*\d{2}\b", value, re.IGNORECASE)
    return match.group(0) if match else ""


def normalize_satellys_time(value):
    match = re.search(r"(\d{1,2})\s*h\s*(\d{2})", value, re.IGNORECASE)
    return f"{int(match.group(1)):02d}:{match.group(2)}" if match else ""


def format_absence_date(value):
    date = datetime.strptime(value, "%d-%m-%Y %Hh%M")
    months = (
        "janvier", "février", "mars", "avril", "mai", "juin",
        "juillet", "août", "septembre", "octobre", "novembre", "décembre",
    )
    return f"{date.day:02d} {months[date.month - 1]} {date.year}"


def format_absence_time(value):
    return datetime.strptime(value, "%d-%m-%Y %Hh%M").strftime("%H:%M")


def format_duration(start, end):
    start_minutes = int(start[:2]) * 60 + int(start[3:])
    end_minutes = int(end[:2]) * 60 + int(end[3:])
    duration = max(0, end_minutes - start_minutes)
    return f"{duration // 60}h{duration % 60:02d}"


def parse_ical(calendar):
    text = calendar.decode("utf-8-sig", errors="replace")
    lines = re.sub(r"\r?\n[ \t]", "", text).splitlines()
    events = []
    current = None
    for line in lines:
        if line == "BEGIN:VEVENT":
            current = {}
            continue
        if line == "END:VEVENT":
            if current is not None:
                events.append(current)
            current = None
            continue
        if current is None or ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.split(";", 1)[0]
        current[key] = unescape_ical(value)

    return [
        {
            "uid": event.get("UID", ""),
            "summary": event.get("SUMMARY", "Cours"),
            "location": event.get("LOCATION", "IUT"),
            "description": parse_description(event.get("DESCRIPTION", "")),
            "dtstart": event.get("DTSTART", ""),
            "dtend": event.get("DTEND", ""),
        }
        for event in events
    ]


def unescape_ical(value):
    return quopri.decodestring(value).decode("utf-8", errors="replace").replace(
        "\\n", "\n"
    ).replace("\\,", ",").replace("\\;", ";").replace("\\\\", "\\")


def parse_description(value):
    salle = re.search(r"Salle:(.*?)\s+Prof:", value)
    prof = re.search(r"Prof:(.*?)\s+Spe:", value)
    spe = re.search(r"Spe:(.*?)(?:\\{2,}|$)", value)
    return {
        "Salle": salle.group(1).strip() if salle else "",
        "Prof": prof.group(1).strip() if prof else "",
        "Spe": spe.group(1).strip() if spe else "",
    }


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
