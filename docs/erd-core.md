# Core ERD: tenancy, identity, students and academics (DRAFT)

Scope: the entities needed for Phases 2 and 3. Other domains from the baseline (experience, skills, placement, offers, etc.)
get their own ERD sections in later phases. Field lists are intentionally minimal and will grow.

Rules applied (baseline Section 09):
- UUID primary keys.
- tenant_id on every tenant-owned row, with tenant-scoped unique constraints and composite foreign keys to prevent cross-tenant references.
- `users` is global (one identity can have memberships in several tenants); everything else below is tenant-owned.
- Row-Level Security on every tenant-owned table (Phase 2).

```mermaid
erDiagram
    TENANTS ||--o{ ORG_UNITS : has
    ORG_UNITS ||--o{ ORG_UNITS : parent_of
    TENANTS ||--o{ MEMBERSHIPS : has
    USERS ||--o{ MEMBERSHIPS : holds
    ORG_UNITS ||--o{ MEMBERSHIPS : scopes
    MEMBERSHIPS ||--o{ ROLE_ASSIGNMENTS : grants
    TENANTS ||--o{ INVITATIONS : issues
    TENANTS ||--o{ PROGRAMS : offers
    PROGRAMS ||--o{ COHORTS : has
    TENANTS ||--o{ STUDENTS : enrols
    USERS ||--o| STUDENTS : may_be
    COHORTS ||--o{ STUDENTS : contains
    STUDENTS ||--o{ ACADEMIC_RECORDS : has
    TENANTS ||--o{ ACADEMIC_IMPORTS : runs
    ACADEMIC_IMPORTS ||--o{ ACADEMIC_RECORDS : produces
    STUDENTS ||--o{ CORRECTION_REQUESTS : raises
    ACADEMIC_RECORDS ||--o{ CORRECTION_REQUESTS : concerns
    TENANTS ||--o{ AUDIT_EVENTS : logs

    TENANTS {
        uuid id PK
        string name
        string status
    }
    ORG_UNITS {
        uuid id PK
        uuid tenant_id FK
        uuid parent_id FK
        string unit_type
        string name
        string code
    }
    USERS {
        uuid id PK
        string auth_subject UK
        string email
        string status
    }
    MEMBERSHIPS {
        uuid id PK
        uuid tenant_id FK
        uuid user_id FK
        uuid org_unit_id FK
        string status
    }
    ROLE_ASSIGNMENTS {
        uuid id PK
        uuid tenant_id FK
        uuid membership_id FK
        string role
    }
    INVITATIONS {
        uuid id PK
        uuid tenant_id FK
        string email
        string role
        uuid org_unit_id FK
        string status
        datetime expires_at
    }
    PROGRAMS {
        uuid id PK
        uuid tenant_id FK
        uuid org_unit_id FK
        string code
        string name
    }
    COHORTS {
        uuid id PK
        uuid tenant_id FK
        uuid program_id FK
        int admission_year
    }
    STUDENTS {
        uuid id PK
        uuid tenant_id FK
        uuid user_id FK
        uuid cohort_id FK
        string enrollment_no
        string full_name
        string official_email
        string status
    }
    ACADEMIC_RECORDS {
        uuid id PK
        uuid tenant_id FK
        uuid student_id FK
        uuid import_id FK
        int semester
        decimal cgpa
        int backlog_count
        string source
    }
    ACADEMIC_IMPORTS {
        uuid id PK
        uuid tenant_id FK
        uuid uploaded_by FK
        string status
        int rows_total
        int rows_failed
    }
    CORRECTION_REQUESTS {
        uuid id PK
        uuid tenant_id FK
        uuid student_id FK
        uuid academic_record_id FK
        string field_name
        string requested_value
        string status
        uuid reviewed_by FK
    }
    AUDIT_EVENTS {
        uuid id PK
        uuid tenant_id FK
        uuid actor_id FK
        string action
        string resource_type
        uuid resource_id
        json before_after
        datetime created_at
    }
```

## Notes
- `enrollment_no` is unique per tenant, not globally.
- `memberships` + `role_assignments` are how access is derived server-side; nothing comes from the browser.
- Correction approval writes the changed value to `academic_records` and an `audit_events` row with before and after values.
- `audit_events` is append-only (no update or delete permission for the runtime database role).
