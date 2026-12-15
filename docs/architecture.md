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

The next backend slice has also begun: GPU absence and iCalendar parsing now
lives in `app/backend/gpu_parsers.py`; the HTTP handler imports those functions
and keeps its existing API responses. Calypso authentication and HTTP calls now
live in `app/backend/calypso_client.py`; grade normalization and report shaping
live in `app/backend/grades.py`.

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
3. **Split backend parsing and Calypso.** In progress: absence/iCalendar
   parsing, note normalization, and Calypso calls are extracted. Next, move
   schedule parsing while keeping the HTTP handler and response contracts stable.
4. **Separate GPU integration and storage.** Give GPU and persistence explicit
   interfaces, then make the route handler compose them.
5. **Update deployment and remove compatibility code.** Change the service
   entry point only after local startup and the deployment health check use the
   new modules successfully.

Each step should be a separate reviewable change. Keep the existing single
server deployment until measurements or operational needs justify distributing
the services.
