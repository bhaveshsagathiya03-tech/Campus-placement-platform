import uuid
from collections import defaultdict

from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.tenancy.db import request_scope
from apps.tenancy.models import Membership, RoleAssignment, Tenant

TENANT_HEADER = "X-Tenant-ID"


def _roles_by_membership(membership_ids):
    roles = defaultdict(list)
    queryset = RoleAssignment.objects.filter(membership_id__in=membership_ids).order_by("role")
    for assignment in queryset:
        roles[assignment.membership_id].append(assignment.role)
    return roles


@api_view(["GET"])
def me(request):
    """Who am I, which tenants do I belong to, and what can I do in the selected one.

    The browser may only *select* a tenant (X-Tenant-ID); the server checks the choice
    against the user's own memberships. With exactly one tenant it is selected automatically.
    """
    user = request.user

    with request_scope(user_id=user.id):
        memberships = list(
            Membership.objects.filter(
                user=user,
                status=Membership.Status.ACTIVE,
                tenant__status=Tenant.Status.ACTIVE,
            ).select_related("tenant")
        )
        roles = _roles_by_membership([m.id for m in memberships])

    tenants = {}
    for membership in memberships:
        entry = tenants.setdefault(
            membership.tenant_id,
            {"id": str(membership.tenant_id), "name": membership.tenant.name, "roles": set()},
        )
        entry["roles"].update(roles[membership.id])

    requested = request.headers.get(TENANT_HEADER)
    selected = None
    if requested:
        try:
            selected = uuid.UUID(requested)
        except ValueError:
            return Response({"detail": f"Invalid {TENANT_HEADER} header."}, status=400)
        if selected not in tenants:
            return Response({"detail": "You are not a member of this tenant."}, status=403)
    elif len(tenants) == 1:
        selected = next(iter(tenants))

    active_tenant = None
    if selected is not None:
        with request_scope(tenant_id=selected, user_id=user.id):
            scoped = list(
                Membership.objects.filter(
                    user=user, tenant_id=selected, status=Membership.Status.ACTIVE
                ).select_related("org_unit")
            )
            scoped_roles = _roles_by_membership([m.id for m in scoped])
        active_tenant = {
            "id": str(selected),
            "name": tenants[selected]["name"],
            "memberships": [
                {
                    "org_unit": {
                        "id": str(m.org_unit_id),
                        "name": m.org_unit.name,
                        "type": m.org_unit.unit_type,
                        "code": m.org_unit.code,
                    },
                    "roles": scoped_roles[m.id],
                }
                for m in scoped
            ],
        }

    return Response(
        {
            "user": {"id": str(user.id), "email": user.email, "full_name": user.full_name},
            "tenants": [
                {**t, "roles": sorted(t["roles"])}
                for t in sorted(tenants.values(), key=lambda t: t["name"])
            ],
            "tenant_selection_required": selected is None and len(tenants) > 1,
            "active_tenant": active_tenant,
        }
    )
