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

## Phases
1. Foundation and decisions
2. Identity, tenancy and RLS
3. Students and academics
4. Experience and evidence
5. Verified Skill Graph
6. Placement Enhancement
7. Gap-bridging and learning paths
8. Placement Orchestrator, part 1
9. Placement Orchestrator, part 2
10. Hardening and pilot

## Open items from baseline Section 20 needed before Phase 2
| Item | Status | Where |
| --- | --- | --- |
| Role catalogue and permission matrix | Proposed, awaiting approval | docs/permissions-and-hierarchy.md |
| Organisational hierarchy | Proposed, awaiting approval | docs/permissions-and-hierarchy.md |
| Academic import schema | Proposed default; replace with the real college sample when available | docs/academic-import-template.csv |
| Core ERD (tenancy, students, academics) | Draft, awaiting review | docs/erd-core.md |
