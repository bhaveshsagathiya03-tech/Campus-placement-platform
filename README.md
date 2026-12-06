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

## Run tests

```
docker compose run --rm backend pytest
```

## Layout

- `backend/` Django project (`config/`) and domain apps (`apps/`)
- `frontend/` Next.js app
- `docs/` decisions and design records
