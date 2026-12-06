"""Let a user see the tenants they belong to, and their own roles, before choosing a tenant.

Read-only (SELECT) policies keyed on the user context. Everything else still requires
the tenant context set by the server after it has checked membership.
"""

from django.db import migrations

UP = [
    "CREATE POLICY member_tenants_select ON tenancy_tenant FOR SELECT "
    "USING (id IN (SELECT tenant_id FROM tenancy_membership WHERE user_id = app_current_user()))",
    "CREATE POLICY own_roles_select ON tenancy_roleassignment FOR SELECT "
    "USING (membership_id IN "
    "(SELECT id FROM tenancy_membership WHERE user_id = app_current_user()))",
]

DOWN = [
    "DROP POLICY IF EXISTS own_roles_select ON tenancy_roleassignment",
    "DROP POLICY IF EXISTS member_tenants_select ON tenancy_tenant",
]


class Migration(migrations.Migration):
    dependencies = [
        ("tenancy", "0010_composite_fks_and_rls"),
    ]

    operations = [
        migrations.RunSQL(sql=UP, reverse_sql=DOWN),
    ]
