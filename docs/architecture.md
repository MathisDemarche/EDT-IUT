# Satellys architecture

## Current shape

Satellys is a small Python web server with a PWA frontend. The backend currently
concentrates HTTP routes, persistent storage, GPU and Calypso integrations, and
data parsing in `app/backend/proxy.py`. The frontend concentrates markup,
Alpine state, view behavior, theme rules, and responsive layout in
`app/frontend/index.html`.

The first change separates the frontend assets while keeping the existing
routes, DOM, API payloads, and deployment entry point intact:

- `app/frontend/index.html`: document structure and Alpine bindings.
- `app/frontend/app.css`: application theme and layout rules.
- `app/frontend/app.js`: application state, UI actions, and data transformations.
- `app/frontend/styles.css`: generated Tailwind utilities.
- `app/frontend/sw.js`: offline shell and static asset cache.

The backend is being split incrementally: GPU absence and iCalendar parsing
live in `app/backend/gpu_parsers.py`; Calypso authentication and HTTP calls live
in `app/backend/calypso_client.py`; grade normalization and report shaping live
in `app/backend/grades.py`; and GPU calendar retrieval with its short-lived
cache lives in `app/backend/schedule_service.py`. The HTTP handler keeps the
existing API responses while these boundaries are introduced.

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
4. **Separate GPU integration and storage.** In progress: calendar fetching and
   caching are extracted. Next, move GPU login/profile and absence retrieval
   behind the same integration boundary, then separate persistence.
5. **Update deployment and remove compatibility code.** Change the service
   entry point only after local startup and the deployment health check use the
   new modules successfully.

Each step should be a separate reviewable change. Keep the existing single
server deployment until measurements or operational needs justify distributing
the services.
