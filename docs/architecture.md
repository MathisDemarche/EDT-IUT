# Satellys architecture

## Current shape

Satellys is a small Python web server with a PWA frontend. `app/backend/proxy.py`
starts the server; HTTP routes and response handling live in
`app/backend/http_handler.py`. Encrypted persistence, GPU/Calypso access, and
parsing live in focused backend modules. The frontend keeps markup and Alpine
bindings in `app/frontend/index.html`, with styling and behavior in separate
assets.

The first change separates the frontend assets while keeping the existing
routes, DOM, API payloads, and deployment entry point intact:

- `app/frontend/index.html`: document structure and Alpine bindings.
- `app/frontend/app.css`: application theme and layout rules.
- `app/frontend/app.js`: application state, UI actions, and data transformations.
- `app/frontend/styles.css`: generated Tailwind utilities.
- `app/frontend/sw.js`: offline shell and static asset cache.

The backend is being split incrementally: GPU absence and iCalendar parsing
live in `app/backend/gpu_parsers.py`; GPU login, profile and absence retrieval
live in `app/backend/gpu_client.py`; calendar retrieval and its short-lived
cache live in `app/backend/schedule_service.py`; Calypso calls and grade
normalization live in `app/backend/calypso_client.py` and
`app/backend/grades.py`; encrypted sessions and student planning data live in
`app/backend/storage.py`; HTTP routes and response formatting live in
`app/backend/http_handler.py`. The existing API responses are preserved.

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
2. **Split frontend behavior by feature.** Extract settings/theme, schedule,
   homework, and notes in small modules. Keep a single Alpine app state until
   feature boundaries are clear.
3. **Split backend parsing and Calypso.** Done: absence/iCalendar parsing,
   note normalization, and Calypso calls are extracted while API responses stay
   stable.
4. **Separate GPU integration and storage.** Done: GPU calendar fetching/cache,
   login/profile/absence retrieval, and encrypted persistence are extracted.
5. **Update deployment and remove compatibility code.** The systemd entry point
   remains `app/backend/proxy.py`; it now only starts the HTTP server and expiry
   worker. Remove compatibility imports after the module layout settles.

Each step should be a separate reviewable change. Keep the existing single
server deployment until measurements or operational needs justify distributing
the services.
