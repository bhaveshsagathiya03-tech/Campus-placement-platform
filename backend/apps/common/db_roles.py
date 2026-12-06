import logging

from django.db import connections

logger = logging.getLogger(__name__)

RUNTIME_ROLE = "app_runtime"

# Tables the runtime role may only read and insert into (never update or delete).
APPEND_ONLY_TABLES = ["tenancy_auditevent"]


def apply_runtime_grants(cursor):
    """Give the restricted runtime role the table privileges it needs. Safe to repeat."""
    cursor.execute(
        f"GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO {RUNTIME_ROLE}"
    )
    cursor.execute(f"GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO {RUNTIME_ROLE}")
    for table in APPEND_ONLY_TABLES:
        cursor.execute(f"REVOKE UPDATE, DELETE, TRUNCATE ON {table} FROM {RUNTIME_ROLE}")


def grant_runtime_privileges_after_migrate(sender, using, **kwargs):
    connection = connections[using]
    if connection.vendor != "postgresql":
        return
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", [RUNTIME_ROLE])
        if cursor.fetchone() is None:
            return
        try:
            apply_runtime_grants(cursor)
        except Exception:  # not connected as the table owner
            logger.warning("Could not apply grants for %s on '%s'.", RUNTIME_ROLE, using)
