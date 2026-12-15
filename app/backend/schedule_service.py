"""GPU calendar retrieval and short-lived per-account caching."""

import hashlib
import threading
import time

if __package__:
    from .gpu_parsers import parse_ical
else:
    from gpu_parsers import parse_ical

ICAL_URL = "https://www.gpu-lr.fr/gpu/gpu2vcs.php"
SCHEDULE_TTL = 300
MAX_CACHE_ENTRIES = 128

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
        if cached and now - cached[0] < SCHEDULE_TTL and not force_refresh:
            return cached[1]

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
    now = time.monotonic()
    with _schedule_cache_lock:
        expired = [
            key for key, value in _schedule_cache.items()
            if now - value[0] >= SCHEDULE_TTL
        ]
        for key in expired:
            _schedule_cache.pop(key, None)
        if (
            cache_key not in _schedule_cache
            and len(_schedule_cache) >= MAX_CACHE_ENTRIES
        ):
            _schedule_cache.pop(next(iter(_schedule_cache)))
        _schedule_cache[cache_key] = (now, events)
    return events
