"""HTTP routes for homework and course evaluation marks."""

import sqlite3

if __package__:
    from .storage import persistent_store
else:
    from storage import persistent_store


def get_homework(handler):
    state = handler._get_browser_session()
    if not handler._browser_session_is_authenticated(state):
        handler.send_json(401, {"error": "Connecte-toi pour consulter tes devoirs."})
        return
    try:
        handler._send_homework(handler._homework_owner_hash(state))
    except (OSError, sqlite3.Error) as error:
        handler.send_json(503, {"error": f"Devoirs indisponibles : {error}"})


def get_course_marks(handler):
    state = handler._get_browser_session()
    if not handler._browser_session_is_authenticated(state):
        handler.send_json(401, {"error": "Connecte-toi pour consulter tes évaluations."})
        return
    try:
        handler._send_course_marks(handler._homework_owner_hash(state))
    except (OSError, sqlite3.Error) as error:
        handler.send_json(503, {"error": f"Évaluations indisponibles : {error}"})


def post_homework(handler, request_data, browser_state):
    if not handler._browser_session_is_authenticated(browser_state):
        handler.send_json(401, {"error": "Connecte-toi pour modifier tes devoirs."})
        return
    owner_hash = handler._homework_owner_hash(browser_state)
    action = str(request_data.get("action", "")).lower()
    if action == "add":
        persistent_store.homework_add(
            owner_hash,
            handler._homework_text(request_data.get("title"), "Titre", 140, required=True),
            handler._homework_text(request_data.get("course"), "Matière", 140),
            handler._homework_date(request_data.get("dueDate")),
            handler._homework_text(request_data.get("notes"), "Détails", 2000),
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
    handler._send_homework(owner_hash)


def post_course_marks(handler, request_data, browser_state):
    if not handler._browser_session_is_authenticated(browser_state):
        handler.send_json(401, {"error": "Connecte-toi pour modifier tes évaluations."})
        return
    course_key = handler._homework_text(request_data.get("courseKey"), "Cours", 300, required=True)
    if "isDs" not in request_data or not isinstance(request_data["isDs"], bool):
        raise ValueError("Marquage d'évaluation invalide.")
    owner_hash = handler._homework_owner_hash(browser_state)
    persistent_store.set_course_mark(owner_hash, course_key, request_data["isDs"])
    handler._send_course_marks(owner_hash)
