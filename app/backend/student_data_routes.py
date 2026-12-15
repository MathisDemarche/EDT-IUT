"""HTTP routes for GPU schedule, absences and Calypso grades."""

import hashlib
import time

if __package__:
    from .browser_sessions import save_browser_session
    from .calypso_client import get_notes
    from .config import ABSENCE_CACHE_TTL, ABSENCE_SCHEMA_VERSION, NOTES_CACHE_TTL
    from .gpu_client import get_absences, get_session
    from .runtime_state import absence_cache, api_cache_lock, notes_cache
    from .schedule_service import get_schedule
else:
    from browser_sessions import save_browser_session
    from calypso_client import get_notes
    from config import ABSENCE_CACHE_TTL, ABSENCE_SCHEMA_VERSION, NOTES_CACHE_TTL
    from gpu_client import get_absences, get_session
    from runtime_state import absence_cache, api_cache_lock, notes_cache
    from schedule_service import get_schedule


def post_student_data(handler, route, request_data, browser_state):
    student_number = str(request_data.get("numeroEtudiant", "") or browser_state.get("numeroEtudiant", "")).strip()
    password = str(request_data.get("password", "") or browser_state.get("password", ""))
    calypso_username = str(request_data.get("calypsoUsername", "") or browser_state.get("calypsoUsername", "")).strip()
    calypso_password = str(request_data.get("calypsoPassword", "") or browser_state.get("calypsoPassword", ""))
    if len(student_number) > 64 or len(password) > 1024 or len(calypso_username) > 256 or len(calypso_password) > 1024:
        handler.send_json(413, {"error": "Identifiants trop longs."})
        return
    week = str(request_data.get("semaine", "42"))
    year = str(request_data.get("annee", "2026"))
    force_refresh = request_data.get("forceRefresh") is True

    if route == "/api/notes":
        post_notes(handler, student_number, password, calypso_username, calypso_password, request_data, force_refresh)
        return

    if not student_number or not password:
        raise ValueError("Numéro étudiant et mot de passe Satellys obligatoires.")

    if route == "/api/absences":
        post_absences(handler, student_number, password, year, force_refresh)
        return

    session, session_lock, gpu_profile = get_session(student_number, password)
    save_browser_session(handler, student_number, password, gpu_profile=gpu_profile)
    events = get_schedule(
        session,
        session_lock,
        student_number,
        password,
        year,
        week,
        force_refresh,
    )
    handler.send_json(200, {"events": events, "profile": gpu_profile})


def post_notes(handler, student_number, password, username, calypso_password, request_data, force_refresh):
    if not username or not calypso_password:
        handler.send_json(200, {
            "authenticated": False,
            "needs_credentials": True,
            "message": "Identifiants Calypso obligatoires.",
        })
        return
    semester_id = str(request_data.get("semesterId", "") or "").strip()
    if len(semester_id) > 128:
        handler.send_json(400, {"error": "Semestre invalide."})
        return
    notes_key = (
        username,
        hashlib.sha256(calypso_password.encode("utf-8")).digest(),
        semester_id,
    )
    now = time.monotonic()
    with api_cache_lock:
        cached_notes = notes_cache.get(notes_key)
        if cached_notes and not force_refresh and now - cached_notes[0] < NOTES_CACHE_TTL:
            handler.send_json(200, cached_notes[1])
            return
    notes = get_notes(username, calypso_password, semester_id)
    if notes.get("authenticated"):
        with api_cache_lock:
            expired = [key for key, value in notes_cache.items() if now - value[0] >= NOTES_CACHE_TTL]
            for key in expired:
                notes_cache.pop(key, None)
            if len(notes_cache) >= 64:
                notes_cache.pop(next(iter(notes_cache)))
            notes_cache[notes_key] = (time.monotonic(), notes)
        save_browser_session(
            handler,
            student_number if student_number and password else None,
            password if student_number and password else None,
            username,
            calypso_password,
        )
    handler.send_json(200, notes)


def post_absences(handler, student_number, password, year, force_refresh):
    password_fingerprint = hashlib.sha256(password.encode("utf-8")).hexdigest()
    absence_key = (student_number, password_fingerprint, year, ABSENCE_SCHEMA_VERSION)
    now = time.monotonic()
    with api_cache_lock:
        cached_absences = absence_cache.get(absence_key)
        if not force_refresh and cached_absences and now - cached_absences[0] < ABSENCE_CACHE_TTL:
            handler.send_json(200, {"absences": cached_absences[1]})
            return
    absences = get_absences(student_number, password)
    save_browser_session(handler, student_number, password)
    cache_put(absence_cache, absence_key, absences, ABSENCE_CACHE_TTL)
    handler.send_json(200, {"absences": absences})


def cache_put(cache, key, value, ttl, max_entries=128):
    now = time.monotonic()
    with api_cache_lock:
        expired = [cache_key for cache_key, entry in cache.items() if now - entry[0] >= ttl]
        for cache_key in expired:
            cache.pop(cache_key, None)
        if key not in cache and len(cache) >= max_entries:
            cache.pop(next(iter(cache)))
        cache[key] = (now, value)
