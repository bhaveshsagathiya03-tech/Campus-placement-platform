from contextlib import contextmanager

from django.db import connections, transaction


@contextmanager
def request_scope(tenant_id=None, user_id=None, using="default"):
    """Set the database tenant/user context for the current transaction only.

    Values come from server-verified membership, never from the browser.
    set_config(..., true) is the parameterised equivalent of SET LOCAL: the setting
    disappears when the transaction ends, so it cannot leak between requests.
    """
    with transaction.atomic(using=using):
        with connections[using].cursor() as cursor:
            if tenant_id is not None:
                cursor.execute(
                    "SELECT set_config('app.current_tenant_id', %s, true)", [str(tenant_id)]
                )
            if user_id is not None:
                cursor.execute(
                    "SELECT set_config('app.current_user_id', %s, true)", [str(user_id)]
                )
        yield
