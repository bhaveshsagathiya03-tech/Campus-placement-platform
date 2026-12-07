# Project handoff: Campus Placement Platform

How to use: start a new chat, attach this file, and say "Continue from the handoff". Keep it in
the repo at docs/HANDOFF.md and update it at the end of each phase.

## People and working style
- One builder (beginner, Windows, PowerShell, Docker Desktop, VS Code) plus Claude as pair-builder and reviewer.
- Paid services are not available. Everything must work on free tiers or locally.
- Claude cannot run code on the builder's machine. Claude writes files, packages them as a zip, and the
  builder extracts with `Expand-Archive -Path "$HOME\Downloads\<name>.zip" -DestinationPath "$HOME" -Force`,
  runs the commands, and pastes back output. Give one clear step at a time, with expected results.
- Never ask for passwords, tokens or secret keys. The Supabase publishable key is public and fine to share.

## Product (from the master discussion record v1.0, 06 Dec 2026)
- Multi-tenant campus placement and skill-intelligence platform.
- Three pillars: Verified Skill Graph, AI-curated Gap-Bridging Engine, Placement Orchestrator.
- Separate states: academic eligibility, role suitability, readiness, selection.
- Guardrails: no fabricated resume claims, no AI final hiring decisions, no student auto-apply,
  no cross-tenant access. AI assists; deterministic rules and humans decide.
- Roles: student, faculty verifier, TPO, recruiter, institution admin, platform operator.
- Hierarchy: tenant > campus > department > program > cohort.
- The decision log is docs/decisions.md. Changes to the baseline are recorded there as numbered
  amendments, never silently. Open items from the record's Section 20 are not filled in silently.

## Stack
Next.js frontend, Django REST modular monolith (apps under backend/apps), PostgreSQL 17 (local Docker;
Supabase as managed database), Supabase Auth for login (interim, replaces Cognito), Docker Compose.
Deferred until paid cloud is possible: AWS (Cognito, ECS, MQ, S3 private storage, SES, KMS), Terraform.

## Security design already built (do not weaken)
- Two DB roles: `app_runtime` (restricted, subject to RLS, owns no tables) and the owner role used only
  by `migrate --database=migrator` and admin commands.
- RLS is enabled and forced on every tenant-owned table, default-deny. Tenant context is set per
  transaction via `apps.tenancy.db.request_scope(tenant_id, user_id)`. Tenant ids never come from the
  browser except as a *selection* (X-Tenant-ID) validated against the user's memberships.
- Composite same-tenant foreign keys; audit events are append-only for the runtime role.
- JWTs verified locally against Supabase JWKS (ES256/RS256 only). A login must be explicitly linked to a
  user via `auth_subject`; email claims are never trusted for linking.
- Every new tenant-owned table needs: tenant_id, RLS policy migration, grants (post_migrate hook),
  cross-tenant tests using the real runtime role.

## Repository layout and commands
- backend/ (Django: config/, apps/common, apps/identity, apps/tenancy), frontend/ (Next.js app router),
  docs/, docker/postgres/init, docker-compose.yml, docker-compose.supabase.yml, .github/workflows/ci.yml.
- Run: `docker compose up -d --build`. Tests: `docker compose run --rm backend pytest -v`.
- Migration check: `docker compose run --rm backend python manage.py makemigrations --check --dry-run`.
- Create tenant: `docker compose run --rm backend python manage.py bootstrap_tenant --name ... --admin-email ... --admin-subject <Supabase UID>`.
- Against Supabase: `$sb = "--env-file", ".env.supabase", "-f", "docker-compose.yml", "-f", "docker-compose.supabase.yml"` then `docker compose @sb run --rm --no-deps backend ...`; `db_status` checks RLS.
- Tests run only against the local database. `.env` and `.env.supabase` are git-ignored.
- Code style: ruff, line length 100 (migrations excluded). Migrations are hand-written when Claude cannot run
  makemigrations; the builder runs `makemigrations --check` to confirm they match the models.

## Gotchas learned
- After adding a frontend dependency: `docker compose rm -s -f -v frontend` then `docker compose up -d --build`
  (the old node_modules volume is otherwise reused). Never `docker compose down -v` unless wiping data on purpose.
- The web app proxies /api to Django and may drop trailing slashes, so API routes accept both forms.
- New Postgres roles are created only when the database volume is first created.
- VS Code asks before pasting multi-line text; choose Paste.

## Status
- Phase 1 (foundation): complete. Phase 2 (identity, tenancy, RLS, Supabase connection, login, web sign-in): complete.
- Web app: /login and a home page showing the user's tenants, roles and a tenant switcher.
- Next: Phase 3 (students and academics): 3a data model with RLS and tests; 3b CSV import with dry run and
  row errors (template: docs/academic-import-template.csv); 3c claiming accounts so students see only their own
  record; 3d admin import page, student dashboard, correction requests (students raise, staff approve).

## Phases
1 Foundation, 2 Identity/tenancy/RLS, 3 Students and academics, 4 Experience and evidence, 5 Verified Skill Graph,
6 Placement Enhancement (AI), 7 Gap-bridging and learning paths, 8 Placement Orchestrator part 1,
9 Placement Orchestrator part 2, 10 Hardening and pilot.
Open question: an AI provider that works without spending money (decide before Phase 6).
