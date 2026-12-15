"""Satellys server startup entry point."""

import os
import threading
from http.server import ThreadingHTTPServer

if __package__:
    from .config import get_server_host, get_server_port
    from .http_handler import SatellysHandler
    from .storage import homework_expiry_worker, persistent_store
else:
    from config import get_server_host, get_server_port
    from http_handler import SatellysHandler
    from storage import homework_expiry_worker, persistent_store


def main():
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    os.chdir(project_root)
    host = get_server_host()
    port = get_server_port()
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


if __name__ == "__main__":
    main()
