import time
import uuid

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from rest_framework.test import APIClient

from apps.identity import supabase_auth
from apps.tenancy.models import Membership, RoleAssignment

ISSUER = "https://test-project.supabase.co/auth/v1"
URL = "/api/v1/me/"


@pytest.fixture
def private_key(settings, monkeypatch):
    settings.SUPABASE_JWT_ISSUER = ISSUER
    key = ec.generate_private_key(ec.SECP256R1())
    monkeypatch.setattr(supabase_auth, "_signing_key", lambda token: key.public_key())
    return key


@pytest.fixture
def people(world):
    """user_a: admin of A and TPO of B. user_b: student of B only. Logins are linked."""
    world.user_a.auth_subject = "sub-a"
    world.user_a.save()
    world.user_b.auth_subject = "sub-b"
    world.user_b.save()
    member_a_in_b = Membership.objects.create(
        tenant=world.tenant_b, user=world.user_a, org_unit=world.unit_b
    )
    RoleAssignment.objects.create(
        tenant=world.tenant_a, membership=world.member_a, role="institution_admin"
    )
    RoleAssignment.objects.create(tenant=world.tenant_b, membership=member_a_in_b, role="tpo")
    RoleAssignment.objects.create(
        tenant=world.tenant_b, membership=world.member_b, role="student"
    )
    return world


def client_for(key, sub):
    now = int(time.time())
    token = jwt.encode(
        {"sub": sub, "iss": ISSUER, "aud": "authenticated", "iat": now, "exp": now + 3600},
        key,
        algorithm="ES256",
        headers={"kid": "test-key"},
    )
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return client


def test_no_token_is_unauthorised(transactional_db):
    assert APIClient().get(URL).status_code == 401


def test_valid_token_without_linked_account_is_unauthorised(private_key, people, as_runtime):
    with as_runtime():
        response = client_for(private_key, "nobody").get(URL)
    assert response.status_code == 401


def test_single_tenant_user_gets_their_tenant_automatically(private_key, people, as_runtime):
    with as_runtime():
        response = client_for(private_key, "sub-b").get(URL)
    assert response.status_code == 200
    body = response.json()
    assert [t["name"] for t in body["tenants"]] == ["College B"]
    assert body["tenant_selection_required"] is False
    active = body["active_tenant"]
    assert active["id"] == str(people.tenant_b.id)
    assert active["memberships"][0]["org_unit"]["name"] == "Campus B"
    assert active["memberships"][0]["roles"] == ["student"]
    assert "College A" not in response.content.decode()


def test_multi_tenant_user_must_choose_a_tenant(private_key, people, as_runtime):
    with as_runtime():
        response = client_for(private_key, "sub-a").get(URL)
    body = response.json()
    assert response.status_code == 200
    assert [t["name"] for t in body["tenants"]] == ["College A", "College B"]
    assert body["tenant_selection_required"] is True
    assert body["active_tenant"] is None


def test_selecting_a_tenant_scopes_the_response(private_key, people, as_runtime):
    with as_runtime():
        client = client_for(private_key, "sub-a")
        in_a = client.get(URL, HTTP_X_TENANT_ID=str(people.tenant_a.id)).json()
        in_b = client.get(URL, HTTP_X_TENANT_ID=str(people.tenant_b.id)).json()
    assert in_a["active_tenant"]["memberships"][0]["roles"] == ["institution_admin"]
    assert in_a["active_tenant"]["memberships"][0]["org_unit"]["name"] == "Campus A"
    assert in_b["active_tenant"]["memberships"][0]["roles"] == ["tpo"]
    assert in_b["active_tenant"]["memberships"][0]["org_unit"]["name"] == "Campus B"


def test_cannot_select_a_tenant_you_do_not_belong_to(private_key, people, as_runtime):
    with as_runtime():
        client = client_for(private_key, "sub-b")
        response = client.get(URL, HTTP_X_TENANT_ID=str(people.tenant_a.id))
        random_tenant = client.get(URL, HTTP_X_TENANT_ID=str(uuid.uuid4()))
    assert response.status_code == 403
    assert random_tenant.status_code == 403


def test_malformed_tenant_header_is_a_bad_request(private_key, people, as_runtime):
    with as_runtime():
        response = client_for(private_key, "sub-b").get(URL, HTTP_X_TENANT_ID="not-a-uuid")
    assert response.status_code == 400
