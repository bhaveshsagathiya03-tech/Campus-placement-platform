import uuid

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import connections, transaction

from apps.tenancy.models import Membership, OrgUnit, RoleAssignment, Tenant
from apps.tenancy.roles import Role


class Command(BaseCommand):
    help = (
        "Create a tenant with one campus and an institution admin, and link the admin to "
        "their login. Runs as the owner database role: the app's runtime role cannot do this."
    )

    def add_arguments(self, parser):
        parser.add_argument("--name", required=True, help="Institution name.")
        parser.add_argument("--campus", default="Main Campus")
        parser.add_argument("--admin-email", required=True)
        parser.add_argument(
            "--admin-subject",
            required=True,
            help="The admin's User UID from Supabase (Authentication > Users).",
        )
        parser.add_argument("--admin-name", default="")
        parser.add_argument("--database", default="migrator")

    def handle(self, *args, **options):
        db = options["database"]
        try:
            subject = str(uuid.UUID(options["admin_subject"]))
        except ValueError as exc:
            raise CommandError("--admin-subject must be the user's UID (a UUID).") from exc
        email = options["admin_email"].strip().lower()
        user_model = get_user_model()
        tenant_id = uuid.uuid4()

        with transaction.atomic(using=db):
            # Satisfy Row-Level Security for this transaction even if the role could bypass it.
            with connections[db].cursor() as cursor:
                cursor.execute(
                    "SELECT set_config('app.current_tenant_id', %s, true)", [str(tenant_id)]
                )

            user = user_model.objects.using(db).filter(email=email).first()
            clash = user_model.objects.using(db).filter(auth_subject=subject)
            if user is not None:
                clash = clash.exclude(pk=user.pk)
            if clash.exists():
                raise CommandError("That login is already linked to a different user.")
            if user is None:
                user = user_model.objects.db_manager(db).create_user(
                    email=email, full_name=options["admin_name"], auth_subject=subject
                )
            elif user.auth_subject not in (None, subject):
                raise CommandError("That email is already linked to a different login.")
            else:
                user.auth_subject = subject
                user.save(using=db)

            tenant = Tenant.objects.using(db).create(id=tenant_id, name=options["name"])
            campus = OrgUnit.objects.using(db).create(
                tenant=tenant,
                unit_type=OrgUnit.UnitType.CAMPUS,
                name=options["campus"],
                code="MAIN",
            )
            membership = Membership.objects.using(db).create(
                tenant=tenant, user=user, org_unit=campus
            )
            RoleAssignment.objects.using(db).create(
                tenant=tenant, membership=membership, role=Role.INSTITUTION_ADMIN
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Created tenant '{tenant.name}' ({tenant.id}) with campus '{campus.name}'. "
                f"{user.email} is its institution admin."
            )
        )
