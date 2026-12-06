# Campus Placement Platform

Multi-tenant campus placement and skill-intelligence platform.
Stack: Next.js + Django REST (modular monolith) + PostgreSQL. See `docs/` for decisions.

## Run locally

Requires Docker Desktop (running).

```
docker compose up --build
```

- Frontend: http://localhost:3000
- API health: http://localhost:8000/api/v1/health/
- API docs (OpenAPI): http://localhost:8000/api/v1/docs/

Stop with `Ctrl + C`, then `docker compose down`.
To wipe the local database completely: `docker compose down -v`.

## Run tests

```
docker compose run --rm backend pytest -v
```

## Database roles (important)

- The app connects as `app_runtime`: restricted, subject to Row-Level Security.
- Migrations run as the owner role through the `migrator` connection:
  `python manage.py migrate --database=migrator` (the compose file does this on start).
- The tenant is never taken from the browser. Server code sets it per transaction with
  `apps.tenancy.db.request_scope(tenant_id, user_id)`.

## Layout

- `backend/` Django project (`config/`) and domain apps (`apps/`)
- `frontend/` Next.js app
- `docs/` decisions and design records
- `docker/` local database setup
