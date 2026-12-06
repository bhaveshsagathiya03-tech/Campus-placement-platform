import os
from contextlib import contextmanager
from types import SimpleNamespace

import psycopg
import pytest
from django.contrib.auth import get_user_model
from django.db import connection

from apps.common.db_roles import RUNTIME_ROLE, apply_runtime_grants
from apps.tenancy.models import Membership, OrgUnit, Tenant

RUNTIME_PASSWORD = os.environ.get("APP_DB_PASSWORD", "app_runtime_dev_password")


@pytest.fixture
def world(transactional_db):
    """Two tenants with one campus and one member each (created as the owner role)."""
    user_model = get_user_model()
    tenant_a = Tenant.objects.create(name="College A")
    tenant_b = Tenant.objects.create(name="College B")
    unit_a = OrgUnit.objects.create(
        tenant=tenant_a, unit_type="campus", name="Campus A", code="CA"
    )
    unit_b = OrgUnit.objects.create(
        tenant=tenant_b, unit_type="campus", name="Campus B", code="CB"
    )
    user_a = user_model.objects.create_user(email="a@example.edu")
    user_b = user_model.objects.create_user(email="b@example.edu")
    member_a = Membership.objects.create(tenant=tenant_a, user=user_a, org_unit=unit_a)
    member_b = Membership.objects.create(tenant=tenant_b, user=user_b, org_unit=unit_b)
    return SimpleNamespace(
        tenant_a=tenant_a,
        tenant_b=tenant_b,
        unit_a=unit_a,
        unit_b=unit_b,
        user_a=user_a,
        user_b=user_b,
        member_a=member_a,
        member_b=member_b,
    )


@pytest.fixture
def runtime_conn(transactional_db):
    """A real connection to the test database as the restricted runtime role."""
    settings_dict = connection.settings_dict
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", [RUNTIME_ROLE])
        if cursor.fetchone() is None:
            cursor.execute(
                f"CREATE ROLE {RUNTIME_ROLE} LOGIN PASSWORD '{RUNTIME_PASSWORD}' "
                "NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS"
            )
        apply_runtime_grants(cursor)
    conn = psycopg.connect(
        dbname=settings_dict["NAME"],
        user=RUNTIME_ROLE,
        password=RUNTIME_PASSWORD,
        host=settings_dict["HOST"],
        port=settings_dict["PORT"],
        autocommit=True,
    )
    yield conn
    conn.close()


@pytest.fixture
def as_runtime(runtime_conn):
    """Make Django's own connection use the restricted runtime role inside a with-block.

    Create test data first (as the owner), then enter the block and call the API,
    so the request is subject to Row-Level Security exactly as in production.
    """

    @contextmanager
    def switch():
        settings_dict = connection.settings_dict
        original = (settings_dict["USER"], settings_dict["PASSWORD"])
        connection.close()
        settings_dict["USER"], settings_dict["PASSWORD"] = RUNTIME_ROLE, RUNTIME_PASSWORD
        try:
            yield
        finally:
            connection.close()
            settings_dict["USER"], settings_dict["PASSWORD"] = original

    return switch
