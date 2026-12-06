# Decision log

Baseline: *Campus Placement Platform - Master Discussion Record v1.0 (06 Dec 2026)*.
Changes to the baseline are recorded here as explicit amendments, never silent edits.

## Amendment 1 - Team size and phasing (06 Dec 2026)
- Team changed from two developers to one developer plus Claude.
- Developer 1 / Developer 2 ownership collapses to one owner; Claude acts as reviewer and pair-builder.
- The 18-week two-developer roadmap is replaced by a 10-phase plan; the 18-week estimate no longer applies and will be re-estimated after Phase 2.
- All product guardrails, security rules and architecture decisions in the baseline remain unchanged.

## Amendment 2 - Local development database (06 Dec 2026)
- Local development uses a Postgres 17 container from Docker Compose.
- Supabase-managed PostgreSQL remains the agreed database provider; it is connected in Phase 2.

## Amendment 3 - Zero-cost stack and interim identity provider (06 Dec 2026)
- AWS is not available for now (a payment method is required), so Amazon Cognito is deferred.
- Supabase Auth is the interim identity provider. The backend verifies provider-issued JWTs behind an adapter; the user table stores a provider-neutral `auth_subject` instead of `cognito_sub`.
- Cognito, ECS Fargate, Amazon MQ, ElastiCache, SES, KMS and Terraform are deferred until AWS access exists. Local Docker equivalents are used in the meantime.
- Security rules are unchanged: server-side membership resolution, RLS, MFA for privileged roles where the provider supports it.

## Amendment 4 - Database roles and RLS mechanics (06 Dec 2026)
- Two connections: `default` = restricted runtime role `app_runtime` (not superuser, no BYPASSRLS, owns no tables); `migrator` = owner role, used only for `migrate --database=migrator`.
- RLS and composite same-tenant foreign keys are created in a Django RunSQL migration (`tenancy/0010`). Default-deny: no tenant context means no rows.
- Tenant context is set per transaction with `set_config(..., true)` (equivalent to SET LOCAL) from server-verified membership.
- `identity.User` (UUID primary key, email login) replaces Django's default user model.
- Audit events are append-only for the runtime role (insert and select only).
- A user can read their own memberships across tenants (read-only policy) so tenant resolution works before a tenant context exists.
- Creating tenants is an owner/platform-operator action, not done through the runtime role.

## Amendment 5 - Supabase connection (06 Dec 2026)
- The backend connects to Supabase through the Session pooler (IPv4-compatible; needs SSL).
- Pooler logins use the form `role.<project-ref>`; the restricted role is `app_runtime`, created by `docs/supabase-bootstrap.sql`.
- Supabase's public Data API is closed for our tables: privileges are revoked from `anon` and `authenticated`. Data access is through Django only.
- Local Docker remains the day-to-day database. Tests run only against the local database.

## Amendment 6 - Login and tenant resolution (06 Dec 2026)
- The backend verifies Supabase access tokens locally with PyJWT against the project's published public keys (JWKS). Only asymmetric algorithms (ES256, RS256) are accepted; unsigned and shared-secret tokens are rejected. Issuer, audience and expiry are enforced; anonymous sign-ins are rejected.
- A verified token is not enough: its `sub` must match `auth_subject` on a user that an administrator linked explicitly. Email claims are never used to link accounts.
- All API endpoints require authentication by default; health and API docs opt out.
- Tenant selection: the browser may send `X-Tenant-ID` only to choose among tenants the server confirms the user belongs to. A user with one tenant gets it automatically.
- Read-only policies (migration 0011) let a user see their own tenants and roles before a tenant is chosen. All other access still needs the tenant context.
- Tenants are created with `manage.py bootstrap_tenant` (owner role), not through the runtime role.

## Amendment 7 - Web sign-in (06 Dec 2026)
- The web app signs users in with Supabase Auth directly (supabase-js, publishable key only) and sends the access token to the Django API as a bearer token. The Django API never sees passwords.
- The session is kept in the browser by supabase-js for now; moving to httpOnly cookies is a hardening item for Phase 10.
- The selected tenant is remembered per browser tab (sessionStorage) and re-validated by the server on every request.
- Role-aware navigation is a placeholder list of areas per role; real pages arrive in later phases.

## Approved defaults (06 Dec 2026)
- Org hierarchy: tenant > campus > department > program > cohort.
- Roles: student, faculty verifier, TPO, recruiter, institution admin, platform operator.
- Permission matrix: docs/permissions-and-hierarchy.md.

## Phases
1. Foundation and decisions (complete)
2. Identity, tenancy and RLS (2a local tenancy and RLS complete; 2b Supabase and 2c login verification complete; 2d web sign-in in progress)
3. Students and academics
4. Experience and evidence
5. Verified Skill Graph
6. Placement Enhancement
7. Gap-bridging and learning paths
8. Placement Orchestrator, part 1
9. Placement Orchestrator, part 2
10. Hardening and pilot

## Open items from baseline Section 20
| Item | Status | Where |
| --- | --- | --- |
| Role catalogue and permission matrix | Approved defaults | docs/permissions-and-hierarchy.md |
| Organisational hierarchy | Approved defaults | docs/permissions-and-hierarchy.md |
| Academic import schema | Default template; replace with the real college sample when available | docs/academic-import-template.csv |
| Core ERD (tenancy, students, academics) | Draft; tenancy part implemented in Phase 2a | docs/erd-core.md |
| Identity provider | Interim: Supabase Auth (Amendment 3) | this file |
| Region | Supabase project in Mumbai if available; AWS deferred | this file |
