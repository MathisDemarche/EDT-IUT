"""Shared Satellys configuration and environment-derived paths."""

import os
import tempfile
from zoneinfo import ZoneInfo

GPU_BASE_URL = "https://www.gpu-lr.fr/"
GPU_LOGIN_URL = GPU_BASE_URL + "sat/index.php?page_param=accueilsatellys.php"
GPU_EDT_URL = GPU_BASE_URL + "gpu/index.php"
GPU_ABSENCES_URL = GPU_BASE_URL + "gpu/index.php?page_param=fpetudiant.php"
GPU_ICAL_URL = GPU_BASE_URL + "gpu/gpu2vcs.php"
CALYPSO_URL = "https://iut-notes.calypso.univ-lr.fr"

BROWSER_SESSION_TTL = 30 * 24 * 60 * 60
BROWSER_SESSION_COOKIE = "__Host-satellys_session"
GPU_SESSION_TTL = 600
MAX_GPU_SESSIONS = 64
MAX_BROWSER_SESSIONS = 2048
SCHEDULE_CACHE_TTL = 300
MAX_SCHEDULE_CACHE_ENTRIES = 128
ABSENCE_CACHE_TTL = 300
NOTES_CACHE_TTL = 300
ABSENCE_SCHEMA_VERSION = 2
MAX_API_REQUEST_BYTES = 1024 * 1024
PARIS_TIME = ZoneInfo("Europe/Paris")


def get_server_host():
    return os.environ.get("SATELLYS_HOST", "0.0.0.0")


def get_server_port():
    return int(os.environ.get("SATELLYS_PORT", "8000"))


def get_state_directory():
    configured_directory = os.environ.get("SATELLYS_STATE_DIR")
    if configured_directory is not None:
        return configured_directory
    if os.name == "nt":
        return os.path.join(tempfile.gettempdir(), "satellys")
    return "/var/lib/satellys"
