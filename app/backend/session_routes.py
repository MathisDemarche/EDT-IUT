"""HTTP route actions for the persistent browser session."""

if __package__:
    from .browser_sessions import browser_session_is_authenticated, clear_browser_session, get_browser_session
else:
    from browser_sessions import browser_session_is_authenticated, clear_browser_session, get_browser_session


def get_session_status(handler):
    state = get_browser_session(handler)
    authenticated = browser_session_is_authenticated(state)
    handler.send_json(200, {
        "authenticated": authenticated,
        "numeroEtudiant": state.get("numeroEtudiant", "") if authenticated else "",
        "hasCalypso": bool(state.get("calypsoUsername") and state.get("calypsoPassword")),
        "calypsoUsername": state.get("calypsoUsername", ""),
        "gpuProfile": state.get("gpuProfile") if isinstance(state.get("gpuProfile"), dict) else {},
        "expiresInDays": 30 if authenticated else 0,
    })


def logout(handler):
    clear_browser_session(handler)
    handler.send_json(200, {"ok": True})
