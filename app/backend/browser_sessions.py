"""Browser cookie/session lifecycle helpers for HTTP routes."""

import secrets
import sqlite3
import time
from http.cookies import SimpleCookie

if __package__:
    from .config import BROWSER_SESSION_COOKIE, BROWSER_SESSION_TTL
    from .storage import persistent_store
else:
    from config import BROWSER_SESSION_COOKIE, BROWSER_SESSION_TTL
    from storage import persistent_store

def browser_session_token(handler):
    cookie = SimpleCookie()
    try:
        cookie.load(handler.headers.get("Cookie", ""))
    except Exception:
        return ""
    item = cookie.get(BROWSER_SESSION_COOKIE)
    return item.value if item else ""


def get_browser_session(handler):
    token = browser_session_token(handler)
    if not token:
        return {}
    try:
        state = persistent_store.load_session(token)
    except (OSError, sqlite3.Error):
        return {}
    if not state:
        handler.pending_cookie = f"{BROWSER_SESSION_COOKIE}=; Path=/; Max-Age=0; Secure; HttpOnly; SameSite=Strict"
        return {}
    try:
        persistent_store.save_session(token, state, int(time.time()) + BROWSER_SESSION_TTL)
    except (OSError, sqlite3.Error):
        return {}
    handler.pending_cookie = f"{BROWSER_SESSION_COOKIE}={token}; Path=/; Max-Age={BROWSER_SESSION_TTL}; Secure; HttpOnly; SameSite=Strict"
    return state


def save_browser_session(
    handler,
    student_number=None,
    password=None,
    calypso_username=None,
    calypso_password=None,
    gpu_profile=None,
):
    existing = get_browser_session(handler)
    token = browser_session_token(handler)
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
    handler.pending_cookie = f"{BROWSER_SESSION_COOKIE}={token}; Path=/; Max-Age={BROWSER_SESSION_TTL}; Secure; HttpOnly; SameSite=Strict"


def clear_browser_session(handler):
    token = browser_session_token(handler)
    try:
        persistent_store.delete_session(token)
    except (OSError, sqlite3.Error):
        pass
    handler.pending_cookie = f"{BROWSER_SESSION_COOKIE}=; Path=/; Max-Age=0; Secure; HttpOnly; SameSite=Strict"


def browser_session_is_authenticated(state):
    return bool(state.get("numeroEtudiant") and state.get("password"))
