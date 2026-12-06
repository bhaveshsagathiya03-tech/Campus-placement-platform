from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = "Show who the app connects as and whether Row-Level Security is protecting the data."

    def handle(self, *args, **options):
        problems = []
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT current_user, rolsuper, rolbypassrls FROM pg_roles "
                "WHERE rolname = current_user"
            )
            user, is_super, bypass_rls = cursor.fetchone()
            self.stdout.write(f"Connected as: {user}")
            self.stdout.write(f"  superuser: {is_super}   bypasses RLS: {bypass_rls}")
            if is_super or bypass_rls:
                problems.append("The app role can bypass Row-Level Security.")

            cursor.execute(
                "SELECT count(*) FROM pg_tables "
                "WHERE schemaname = 'public' AND tableowner = current_user"
            )
            owned = cursor.fetchone()[0]
            self.stdout.write(f"  tables owned by this role: {owned}")
            if owned:
                problems.append("The app role owns tables (RLS could be bypassed by the owner).")

            cursor.execute(
                "SELECT relname, relrowsecurity, relforcerowsecurity FROM pg_class "
                "WHERE relkind = 'r' AND relname ~ '^tenancy_' ORDER BY relname"
            )
            rows = cursor.fetchall()
            self.stdout.write("Row-Level Security on tenancy tables:")
            if not rows:
                problems.append("No tenancy tables found. Have migrations been run?")
            for name, enabled, forced in rows:
                self.stdout.write(f"  {name}: enabled={enabled} forced={forced}")
                if not (enabled and forced):
                    problems.append(f"RLS is not enabled and forced on {name}.")

            if rows:
                cursor.execute("SELECT count(*) FROM tenancy_tenant")
                visible = cursor.fetchone()[0]
                self.stdout.write(f"Tenants visible with no tenant context: {visible} (must be 0)")
                if visible:
                    problems.append("Rows are visible without a tenant context.")

        if problems:
            self.stdout.write(self.style.ERROR("PROBLEMS FOUND:"))
            for problem in problems:
                self.stdout.write(self.style.ERROR(f"  - {problem}"))
        else:
            self.stdout.write(self.style.SUCCESS("All checks passed."))
