"""Process-local state shared by the API route modules."""

import threading

absence_cache = {}
notes_cache = {}
api_cache_lock = threading.Lock()
