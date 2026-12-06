"""Test settings: tests connect as the owner role so pytest can create the test database.
RLS behaviour is tested separately through a real connection as the restricted runtime role."""

from .settings import *  # noqa: F403
from .settings import DATABASES as _BASE_DATABASES

DATABASES = {"default": dict(_BASE_DATABASES["migrator"])}
