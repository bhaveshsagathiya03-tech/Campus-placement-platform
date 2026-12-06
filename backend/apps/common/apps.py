from django.apps import AppConfig
from django.db.models.signals import post_migrate


class CommonConfig(AppConfig):
    name = "apps.common"

    def ready(self):
        from .db_roles import grant_runtime_privileges_after_migrate

        post_migrate.connect(grant_runtime_privileges_after_migrate, sender=self)
