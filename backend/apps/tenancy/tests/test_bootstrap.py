import uuid

from django.contrib.auth import get_user_model
from django.core.management import call_command

from apps.tenancy.models import Membership, RoleAssignment


def test_bootstrap_tenant_creates_tenant_campus_and_admin(transactional_db):
    subject = str(uuid.uuid4())
    call_command(
        "bootstrap_tenant",
        "--name",
        "Demo College",
        "--admin-email",
        "Admin@Example.edu",
        "--admin-subject",
        subject,
        "--database",
        "default",
    )
    user = get_user_model().objects.get(email="admin@example.edu")
    assert user.auth_subject == subject
    membership = Membership.objects.get(user=user)
    assert membership.org_unit.name == "Main Campus"
    assert membership.tenant.name == "Demo College"
    assert RoleAssignment.objects.get(membership=membership).role == "institution_admin"
