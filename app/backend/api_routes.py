"""Route dispatchers grouped by session, planning and student-data domains."""

from datetime import datetime

if __package__:
    from .browser_sessions import get_browser_session
    from .planning_routes import get_course_marks, get_homework, post_course_marks, post_homework
    from .session_routes import get_session_status, logout
    from .student_data_routes import post_student_data
else:
    from browser_sessions import get_browser_session
    from planning_routes import get_course_marks, get_homework, post_course_marks, post_homework
    from session_routes import get_session_status, logout
    from student_data_routes import post_student_data

POST_ROUTES = {
    "/api/emploi-du-temps",
    "/api/absences",
    "/api/notes",
    "/api/homework",
    "/api/course-marks",
    "/api/session/logout",
}


def dispatch_get(handler, route):
    routes = {
        "/api/session": get_session_status,
        "/api/homework": get_homework,
        "/api/course-marks": get_course_marks,
    }
    route_handler = routes.get(route)
    if route_handler:
        route_handler(handler)
        return True
    if route == "/api/health":
        handler.send_json(200, {
            "ok": True,
            "service": "satellys-proxy",
            "timestamp": datetime.now().isoformat(timespec="seconds"),
        })
        return True
    return False


def dispatch_post(handler, route, request_data):
    if route == "/api/session/logout":
        logout(handler)
        return
    browser_state = get_browser_session(handler)
    if route == "/api/homework":
        post_homework(handler, request_data, browser_state)
    elif route == "/api/course-marks":
        post_course_marks(handler, request_data, browser_state)
    else:
        post_student_data(handler, route, request_data, browser_state)
