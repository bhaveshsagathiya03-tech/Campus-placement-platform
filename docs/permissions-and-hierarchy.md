# Roles, permissions and organisational hierarchy (APPROVED DEFAULTS)

Status: approved as working defaults on 06 Dec 2026. Replace with institution-specific rules once the real college confirms them.
Baseline reference: Master Discussion Record v1.0, Sections 03, 06, 10, 11.

## Organisational hierarchy

tenant (college / institution)
  -> campus
    -> department
      -> program
        -> cohort (admission year)

- Every membership is bound to one tenant and one org unit (its scope).
- A membership on a parent unit covers its children. This is the only way wider access arises; it is never assumed.
- University-wide or group-level access needs an explicit, policy-bound membership. Tenant IDs are never taken from the browser.

## Roles

| Role | Typical scope | Notes |
| --- | --- | --- |
| student | own record only | |
| faculty_verifier | assigned department / program | reviews evidence and contributions |
| tpo | tenant or campus | runs placement operations |
| recruiter | one company, specific drives | sees only authorised applicants and permitted fields |
| institution_admin | tenant | users, invitations, units, policy; MFA required |
| platform_operator | platform | no routine access to tenant data; every access logged |

## Permission matrix (V = view, E = edit/create, A = approve/decide, - = none)

| Resource | Student | Faculty | TPO | Recruiter | Inst. admin |
| --- | --- | --- | --- | --- | --- |
| Own profile and experiences | V, E | - | V | - | V |
| Official academic record | V (raise correction) | V | V | - | V, E (import) |
| Correction requests | create | - | A | - | A |
| Evidence and contributions | V, E (own) | V, A (verify) | V | - | V |
| Skills and verification status | V (own) | A | V | - | V |
| Resume and Placement Enhancement | V, E (own) | - | - | - | - |
| Companies and recruiters | - | - | V, E | V (own company) | V |
| Job drives | V (eligible) | - | V, E | V, E (own drives) | V |
| Eligibility rules | V (reasons) | - | V, E | V | V |
| Applications | create / V (own) | - | V, A | V (authorised) | V |
| Interviews and results | V (own) | - | V, E | V, E (own drives) | V |
| Offers | V, respond (own) | - | V, E | V, E (permitted) | V |
| Reports and dashboards | - | - | V | - | V |
| Users, invitations, org units, policy | - | - | - | - | V, E |

Rules that apply to every row:
- A role is not enough; every request also passes resource-level and tenant checks.
- Privileged actions (corrections, verification decisions, eligibility changes, state transitions) are written to the audit log.
- Students never edit official academic records or verification outcomes.
- AI never approves anything in the A column.
