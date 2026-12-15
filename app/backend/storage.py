"""Encrypted SQLite storage for browser sessions and student planning data."""

import hashlib
import hmac
import json
import os
import sqlite3
import tempfile
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from cryptography.fernet import Fernet, InvalidToken

MAX_BROWSER_SESSIONS = 2048
PARIS_TIME = ZoneInfo("Europe/Paris")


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
