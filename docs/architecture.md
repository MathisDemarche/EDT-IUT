# Satellys architecture

## Current shape

Satellys is a small Python web server with a PWA frontend. `app/backend/proxy.py`
starts the server; `app/backend/http_handler.py` handles HTTP details; route
dispatch and domain actions live in `app/backend/api_routes.py` and focused
route modules. Encrypted persistence, GPU/Calypso access, and parsing live in
their own backend modules. The frontend keeps markup and Alpine bindings in
`app/frontend/index.html`, with styling and behavior in separate assets.

The first change separates the frontend assets while keeping the existing
routes, DOM, API payloads, and deployment entry point intact:

- `app/frontend/index.html`: document structure and Alpine bindings.
- `app/frontend/app.css`: application theme and layout rules.
- `app/frontend/app.js`: application state, UI actions, and data transformations.
- `app/frontend/modules/catalog.js`: IUT subject catalog.
- `app/frontend/modules/calendar.js`: ISO week and year calculations.
- `app/frontend/modules/theme.js`: theme, accent, and display-mode actions.
- `app/frontend/modules/notes.js`: Calypso notes, semester filtering, and grade projections.
- `app/frontend/modules/homework.js`: homework, expiry, subject grouping, and course selectors.
- `app/frontend/modules/absences.js`: absence retrieval, normalization, grouping, and display helpers.
- `app/frontend/styles.css`: generated Tailwind utilities.
- `app/frontend/sw.js`: offline shell and static asset cache.

The backend is being split incrementally: GPU absence and iCalendar parsing
live in `app/backend/gpu_parsers.py`; GPU login, profile and absence retrieval
live in `app/backend/gpu_client.py`; calendar retrieval and its short-lived
cache live in `app/backend/schedule_service.py`; Calypso calls and grade
normalization live in `app/backend/calypso_client.py` and
`app/backend/grades.py`; encrypted sessions and student planning data live in
`app/backend/storage.py`; HTTP transport lives in `app/backend/http_handler.py`;
session, homework/DS, and student-data routes live in
`app/backend/session_routes.py`, `app/backend/planning_routes.py`, and
`app/backend/student_data_routes.py`. Cookie/session lifecycle is isolated in
`app/backend/browser_sessions.py`; homework field checks live in
`app/backend/planning_validation.py`. Shared URLs, timeouts, limits and storage
paths live in `app/backend/config.py`; API caches and their lock live in
`app/backend/runtime_state.py`. Integration-specific caches remain with their
own clients. The existing API responses are preserved.

## Target shape

Keep one deployable application for now. Split by responsibility inside that
application before considering separate services:

```text
app/
  backend/
    proxy.py                 # server startup and compatibility entry point
    satellys/
      config.py
      http/                  # route handling and response helpers
      storage/               # encrypted sessions and homework persistence
      integrations/
        gpu.py
        calypso.py
      domain/
        schedule.py
        absences.py
        grades.py
  frontend/
    index.html
    app.css
    app.js
    modules/                 # introduced gradually after asset separation
    styles.css
```

## Migration steps

1. **Separate frontend assets.** Done: inline CSS and JavaScript are cached
   separately. Preserve the current app behavior and HTTP API.
2. **Split frontend behavior by feature.** In progress: subject catalog,
   calendar, theme, notes, homework, and absence behavior use separate modules.
   `app.js` keeps the shared Alpine state and startup/session orchestration;
   remaining feature actions can move as their boundaries become clear.
3. **Split backend parsing and Calypso.** Done: absence/iCalendar parsing,
   note normalization, and Calypso calls are extracted while API responses stay
   stable.
4. **Separate GPU integration and storage.** Done: GPU calendar fetching/cache,
   login/profile/absence retrieval, and encrypted persistence are extracted.
5. **Update deployment and remove compatibility code.** The systemd entry point
   remains `app/backend/proxy.py`; it starts the HTTP server and expiry worker.
   Direct-script and package imports remain supported for local and deployed
   startup.
6. **Centralize configuration and process state.** Done: shared service URLs,
   retention windows, limits, and environment-derived paths live in
   `config.py`; shared API caches live in `runtime_state.py`.

Each step should be a separate reviewable change. Keep the existing single
server deployment until measurements or operational needs justify distributing
the services.
