"""Composite same-tenant foreign keys and Row-Level Security for tenant-owned tables.

RLS is default-deny: with no tenant context set, a restricted role sees no rows.
The tenant context is set per transaction by apps.tenancy.db.request_scope().
"""

from django.db import migrations

TENANT_TABLES = [
    "tenancy_orgunit",
    "tenancy_membership",
    "tenancy_roleassignment",
    "tenancy_invitation",
    "tenancy_auditevent",
]

FK_STATEMENTS = [
    (
        "ALTER TABLE tenancy_orgunit ADD CONSTRAINT orgunit_parent_same_tenant "
        "FOREIGN KEY (parent_id, tenant_id) REFERENCES tenancy_orgunit (id, tenant_id)",
        "ALTER TABLE tenancy_orgunit DROP CONSTRAINT orgunit_parent_same_tenant",
    ),
    (
        "ALTER TABLE tenancy_membership ADD CONSTRAINT membership_orgunit_same_tenant "
        "FOREIGN KEY (org_unit_id, tenant_id) REFERENCES tenancy_orgunit (id, tenant_id)",
        "ALTER TABLE tenancy_membership DROP CONSTRAINT membership_orgunit_same_tenant",
    ),
    (
        "ALTER TABLE tenancy_roleassignment ADD CONSTRAINT roleassignment_membership_same_tenant "
        "FOREIGN KEY (membership_id, tenant_id) REFERENCES tenancy_membership (id, tenant_id)",
        "ALTER TABLE tenancy_roleassignment DROP CONSTRAINT roleassignment_membership_same_tenant",
    ),
    (
        "ALTER TABLE tenancy_invitation ADD CONSTRAINT invitation_orgunit_same_tenant "
        "FOREIGN KEY (org_unit_id, tenant_id) REFERENCES tenancy_orgunit (id, tenant_id)",
        "ALTER TABLE tenancy_invitation DROP CONSTRAINT invitation_orgunit_same_tenant",
    ),
]

FUNCTIONS_UP = [
    "CREATE OR REPLACE FUNCTION app_current_tenant() RETURNS uuid LANGUAGE sql STABLE "
    "AS $$ SELECT NULLIF(current_setting('app.current_tenant_id', true), '')::uuid $$",
    "CREATE OR REPLACE FUNCTION app_current_user() RETURNS uuid LANGUAGE sql STABLE "
    "AS $$ SELECT NULLIF(current_setting('app.current_user_id', true), '')::uuid $$",
]
FUNCTIONS_DOWN = [
    "DROP FUNCTION IF EXISTS app_current_user()",
    "DROP FUNCTION IF EXISTS app_current_tenant()",
]


def rls_up(table, column="tenant_id"):
    return [
        f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY",
        f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY",
        f"CREATE POLICY tenant_isolation ON {table} "
        f"USING ({column} = app_current_tenant()) WITH CHECK ({column} = app_current_tenant())",
    ]


def rls_down(table):
    return [
        f"DROP POLICY IF EXISTS tenant_isolation ON {table}",
        f"ALTER TABLE {table} NO FORCE ROW LEVEL SECURITY",
        f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY",
    ]


up = [fk_up for fk_up, _ in FK_STATEMENTS] + FUNCTIONS_UP
down = []

up += rls_up("tenancy_tenant", column="id")
for table in TENANT_TABLES:
    up += rls_up(table)

# A user may read their own memberships across tenants (needed to resolve which
# tenants they belong to before a tenant context exists). Read-only.
up.append(
    "CREATE POLICY own_memberships_select ON tenancy_membership FOR SELECT "
    "USING (user_id = app_current_user())"
)

down.append("DROP POLICY IF EXISTS own_memberships_select ON tenancy_membership")
for table in reversed(TENANT_TABLES):
    down += rls_down(table)
down += rls_down("tenancy_tenant")
down += FUNCTIONS_DOWN
down += [fk_down for _, fk_down in reversed(FK_STATEMENTS)]


class Migration(migrations.Migration):
    dependencies = [
        ("tenancy", "0001_initial"),
    ]

    operations = [
        migrations.RunSQL(sql=up, reverse_sql=down),
    ]
