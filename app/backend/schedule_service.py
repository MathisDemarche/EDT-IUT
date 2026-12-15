"""GPU calendar retrieval and short-lived per-account caching."""

import hashlib
import threading
import time

if __package__:
    from .config import GPU_ICAL_URL, MAX_SCHEDULE_CACHE_ENTRIES, SCHEDULE_CACHE_TTL
    from .gpu_parsers import parse_ical
else:
    from config import GPU_ICAL_URL, MAX_SCHEDULE_CACHE_ENTRIES, SCHEDULE_CACHE_TTL
    from gpu_parsers import parse_ical

_schedule_cache = {}
_schedule_cache_lock = threading.Lock()


def get_schedule(
    session,
    session_lock,
    student_number,
    password,
    year,
    week,
    force_refresh=False,
):
    """Return a student's GPU calendar events, reusing a fresh cached result."""
    password_fingerprint = hashlib.sha256(password.encode("utf-8")).digest()
    cache_key = (student_number, password_fingerprint, year, week)
    now = time.monotonic()

    with _schedule_cache_lock:
        cached = _schedule_cache.get(cache_key)
        if cached and now - cached[0] < SCHEDULE_CACHE_TTL and not force_refresh:
            return cached[1]

    with session_lock:
        calendar = session.get(
            GPU_ICAL_URL,
            params={
                "semaine": week,
                "prof_etu": "ETU",
                "etudiant": student_number,
            },
            timeout=(5, 10),
        )
        calendar.raise_for_status()

    events = parse_ical(calendar.content)
    now = time.monotonic()
    with _schedule_cache_lock:
        expired = [
            key for key, value in _schedule_cache.items()
            if now - value[0] >= SCHEDULE_CACHE_TTL
        ]
        for key in expired:
            _schedule_cache.pop(key, None)
        if (
            cache_key not in _schedule_cache
            and len(_schedule_cache) >= MAX_SCHEDULE_CACHE_ENTRIES
        ):
            _schedule_cache.pop(next(iter(_schedule_cache)))
        _schedule_cache[cache_key] = (now, events)
    return events
