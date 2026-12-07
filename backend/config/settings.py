import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-insecure-key-change-me")
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,backend").split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "drf_spectacular",
    "apps.common",
    "apps.identity",
    "apps.tenancy",
]

AUTH_USER_MODEL = "identity.User"

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

# The web app proxies /api/ to this server and may drop the trailing slash. API routes accept
# both forms, so Django must not redirect between them (that caused an endless redirect loop).
APPEND_SLASH = False

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

_DB_HOST = os.environ.get("POSTGRES_HOST", "localhost")
_DB_PORT = os.environ.get("POSTGRES_PORT", "5432")
_DB_NAME = os.environ.get("POSTGRES_DB", "placement")
_DB_SSLMODE = os.environ.get("POSTGRES_SSLMODE", "prefer")

DATABASES = {
    # Runtime connection: restricted role, subject to Row-Level Security.
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": _DB_NAME,
        "USER": os.environ.get("APP_DB_USER", "app_runtime"),
        "PASSWORD": os.environ.get("APP_DB_PASSWORD", "app_runtime_dev_password"),
        "HOST": _DB_HOST,
        "PORT": _DB_PORT,
        "OPTIONS": {"sslmode": _DB_SSLMODE},
    },
    # Migration connection: owner role. Used only for `migrate --database=migrator`.
    "migrator": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": _DB_NAME,
        "USER": os.environ.get("POSTGRES_USER", "placement"),
        "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "placement_dev_password"),
        "HOST": _DB_HOST,
        "PORT": _DB_PORT,
        "OPTIONS": {"sslmode": _DB_SSLMODE},
    },
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    # Secure by default: every endpoint needs a verified login unless it opts out.
    "DEFAULT_AUTHENTICATION_CLASSES": ["apps.identity.authentication.SupabaseJWTAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
}

# Identity provider: Supabase Auth (interim, see docs/decisions.md Amendment 3).
SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_JWT_ISSUER = f"{SUPABASE_URL}/auth/v1" if SUPABASE_URL else ""
SUPABASE_JWKS_URL = f"{SUPABASE_JWT_ISSUER}/.well-known/jwks.json" if SUPABASE_URL else ""
SUPABASE_JWT_AUDIENCE = "authenticated"
SUPABASE_JWT_ALGORITHMS = ["ES256", "RS256"]

SPECTACULAR_SETTINGS = {
    "TITLE": "Campus Placement Platform API",
    "DESCRIPTION": "Versioned REST API (v1).",
    "VERSION": "0.1.0",
    "SERVE_INCLUDE_SCHEMA": False,
}
