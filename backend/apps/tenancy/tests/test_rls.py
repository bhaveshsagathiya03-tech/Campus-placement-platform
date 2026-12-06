import psycopg
import pytest
from django.db import IntegrityError, connection, transaction

from apps.tenancy.db import request_scope
from apps.tenancy.models import Membership, OrgUnit, RoleAssignment

TENANT_TABLES = [
    "tenancy_tenant",
    "tenancy_orgunit",
    "tenancy_membership",
    "tenancy_roleassignment",
    "tenancy_invitation",
    "tenancy_auditevent",
]


def run_as(conn, sql, params=None, tenant=None, user=None):
    """Run one statement as the runtime role inside a transaction with the given context."""
    with conn.transaction():
        with conn.cursor() as cur:
            if tenant is not None:
                cur.execute("SELECT set_config('app.current_tenant_id', %s, true)", [str(tenant)])
            if user is not None:
                cur.execute("SELECT set_config('app.current_user_id', %s, true)", [str(user)])
            cur.execute(sql, params)
            rows = cur.fetchall() if cur.description else []
            return rows, cur.rowcount


def test_runtime_role_is_restricted(runtime_conn):
    rows, _ = run_as(
        runtime_conn, "SELECT rolsuper, rolbypassrls FROM pg_roles WHERE rolname = current_user"
    )
    assert rows == [(False, False)]
    rows, _ = run_as(
        runtime_conn,
        "SELECT count(*) FROM pg_tables WHERE schemaname = 'public' AND tableowner = current_user",
    )
    assert rows == [(0,)]


def test_rls_enabled_and_forced_on_all_tenant_tables(runtime_conn):
    rows, _ = run_as(
        runtime_conn,
        "SELECT relname, relrowsecurity, relforcerowsecurity FROM pg_class WHERE relname = ANY(%s)",
        [TENANT_TABLES],
    )
    assert {r[0] for r in rows} == set(TENANT_TABLES)
    assert all(r[1] and r[2] for r in rows)


def test_no_tenant_context_sees_nothing(world, runtime_conn):
    rows, _ = run_as(runtime_conn, "SELECT id FROM tenancy_orgunit")
    assert rows == []
    rows, _ = run_as(runtime_conn, "SELECT id FROM tenancy_tenant")
    assert rows == []


def test_each_tenant_sees_only_its_own_rows(world, runtime_conn):
    rows, _ = run_as(runtime_conn, "SELECT id FROM tenancy_orgunit", tenant=world.tenant_a.id)
    assert rows == [(world.unit_a.id,)]
    rows, _ = run_as(runtime_conn, "SELECT id FROM tenancy_orgunit", tenant=world.tenant_b.id)
    assert rows == [(world.unit_b.id,)]
    rows, _ = run_as(runtime_conn, "SELECT id FROM tenancy_tenant", tenant=world.tenant_a.id)
    assert rows == [(world.tenant_a.id,)]


def test_guessing_another_tenants_uuid_returns_nothing(world, runtime_conn):
    rows, _ = run_as(
        runtime_conn,
        "SELECT id FROM tenancy_orgunit WHERE id = %s",
        [world.unit_b.id],
        tenant=world.tenant_a.id,
    )
    assert rows == []


def test_cannot_update_or_delete_another_tenants_rows(world, runtime_conn):
    _, updated = run_as(
        runtime_conn,
        "UPDATE tenancy_orgunit SET name = 'hacked' WHERE id = %s",
        [world.unit_b.id],
        tenant=world.tenant_a.id,
    )
    assert updated == 0
    _, deleted = run_as(
        runtime_conn,
        "DELETE FROM tenancy_orgunit WHERE id = %s",
        [world.unit_b.id],
        tenant=world.tenant_a.id,
    )
    assert deleted == 0
    world.unit_b.refresh_from_db()
    assert world.unit_b.name == "Campus B"


def test_cannot_insert_into_another_tenant(world, runtime_conn):
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        run_as(
            runtime_conn,
            "INSERT INTO tenancy_orgunit (id, tenant_id, parent_id, unit_type, name, code) "
            "VALUES (gen_random_uuid(), %s, NULL, 'campus', 'Evil', 'EV')",
            [world.tenant_b.id],
            tenant=world.tenant_a.id,
        )


def test_user_sees_only_own_memberships_without_tenant_context(world, runtime_conn):
    rows, _ = run_as(runtime_conn, "SELECT id FROM tenancy_membership", user=world.user_a.id)
    assert rows == [(world.member_a.id,)]
    _, updated = run_as(
        runtime_conn,
        "UPDATE tenancy_membership SET status = 'revoked'",
        user=world.user_a.id,
    )
    assert updated == 0


def test_audit_events_are_append_only(world, runtime_conn):
    _, inserted = run_as(
        runtime_conn,
        "INSERT INTO tenancy_auditevent "
        "(id, tenant_id, action, resource_type, before_after, created_at) "
        "VALUES (gen_random_uuid(), %s, 'test', 'orgunit', '{}'::jsonb, now())",
        [world.tenant_a.id],
        tenant=world.tenant_a.id,
    )
    assert inserted == 1
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        run_as(
            runtime_conn,
            "UPDATE tenancy_auditevent SET action = 'changed'",
            tenant=world.tenant_a.id,
        )
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        run_as(runtime_conn, "DELETE FROM tenancy_auditevent", tenant=world.tenant_a.id)


def test_composite_foreign_keys_block_cross_tenant_references(world):
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            OrgUnit.objects.create(
                tenant=world.tenant_a,
                parent=world.unit_b,
                unit_type="department",
                name="Bad",
                code="BAD",
            )
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Membership.objects.create(
                tenant=world.tenant_a, user=world.user_b, org_unit=world.unit_b
            )


def test_request_scope_sets_context_for_the_transaction(world):
    with request_scope(tenant_id=world.tenant_a.id, user_id=world.user_a.id):
        with connection.cursor() as cursor:
            cursor.execute("SELECT app_current_tenant(), app_current_user()")
            assert cursor.fetchone() == (world.tenant_a.id, world.user_a.id)
    with connection.cursor() as cursor:
        cursor.execute("SELECT app_current_tenant()")
        assert cursor.fetchone() == (None,)


def test_user_sees_own_tenants_and_roles_but_nobody_elses(world, runtime_conn):
    RoleAssignment.objects.create(
        tenant=world.tenant_a, membership=world.member_a, role="student"
    )
    RoleAssignment.objects.create(tenant=world.tenant_b, membership=world.member_b, role="tpo")
    rows, _ = run_as(runtime_conn, "SELECT id FROM tenancy_tenant", user=world.user_a.id)
    assert rows == [(world.tenant_a.id,)]
    rows, _ = run_as(runtime_conn, "SELECT role FROM tenancy_roleassignment", user=world.user_a.id)
    assert rows == [("student",)]
    _, updated = run_as(
        runtime_conn, "UPDATE tenancy_tenant SET name = 'hacked'", user=world.user_a.id
    )
    assert updated == 0
