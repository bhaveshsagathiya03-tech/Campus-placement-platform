# Connecting the backend to Supabase

Day-to-day development stays on the local Docker database. Supabase is the managed database
the project will use, and this setup proves the stack works there.

## One-time setup

1. In the Supabase dashboard, open your project and click **Connect**. Choose **Session pooler**.
   Note the host, port, and user (`postgres.<project-ref>`). The database is `postgres`.
   If you forgot the database password: Project Settings, Database, Reset database password.
2. Open **SQL Editor**, paste `docs/supabase-bootstrap.sql` after replacing the placeholder
   password, and run it.
3. Copy `.env.supabase.example` to `.env.supabase` and fill in the values. Never commit it
   (it is git-ignored).

## Commands (PowerShell, from the repo folder)

```
$sb = "--env-file", ".env.supabase", "-f", "docker-compose.yml", "-f", "docker-compose.supabase.yml"
docker compose @sb run --rm --no-deps backend python manage.py migrate --database=migrator
docker compose @sb run --rm --no-deps backend python manage.py db_status
```

`db_status` should end with "All checks passed."

## Rules

- Run the test suite only against the local database (`docker compose run --rm backend pytest -v`).
  Never point tests at Supabase.
- Supabase free projects pause after about a week of inactivity; restore from the dashboard.
- The browser never talks to Supabase tables. Data access goes through Django only.
