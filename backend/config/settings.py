"""Django settings for headless portfolio CMS and API backend."""

import os
import sys
from pathlib import Path
from typing import Mapping

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

MIGRATION_COMMANDS = {
    "migrate",
    "makemigrations",
    "showmigrations",
    "sqlmigrate",
    "squashmigrations",
}

IS_TESTING = (
    "test" in sys.argv
    or "pytest" in sys.modules
    or any("pytest" in arg for arg in sys.argv)
    or bool(os.getenv("PYTEST_CURRENT_TEST"))
)

DEBUG = os.getenv("DJANGO_DEBUG", "False").lower() in {"1", "true", "yes"}

IS_CLI_SCHEMA_OR_CHECK = (
    len(sys.argv) > 1
    and sys.argv[1] in {"makemigrations", "showmigrations", "sqlmigrate", "help", "check"}
    and "--deploy" not in sys.argv
)

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    if DEBUG or IS_TESTING or IS_CLI_SCHEMA_OR_CHECK:
        SECRET_KEY = "django-insecure-local-dev-and-test-only"
    else:
        raise ImproperlyConfigured("DJANGO_SECRET_KEY must be set when DEBUG is False.")

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv(
        "DJANGO_ALLOWED_HOSTS",
        "api.agarkar.tech,agarkarportfolio.pythonanywhere.com,agarkar.tech,pranavportfolioapi-gza2e7a3ekb2accv.indiasouthcentral-01.azurewebsites.net,localhost,127.0.0.1",
    ).split(",")
    if host.strip()
]
if IS_TESTING and "testserver" not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append("testserver")


def _is_migration_command(argv: list[str], env: Mapping[str, str]) -> bool:
    if env.get("USE_DIRECT_URL", "").lower() in {"1", "true", "yes"}:
        return True
    return len(argv) > 1 and argv[1] in MIGRATION_COMMANDS


def build_database_config(
    argv: list[str] | None = None, env: Mapping[str, str] | None = None
) -> dict:
    """Resolve Neon direct URL for migrations or pooled URL with cursor/health settings."""
    argv = argv if argv is not None else sys.argv
    env = env if env is not None else os.environ

    direct_url = env.get("DIRECT_URL", "").strip()
    pooled_url = env.get("DATABASE_URL", "").strip()

    if direct_url and _is_migration_command(argv, env):
        return dj_database_url.parse(
            direct_url,
            conn_max_age=0,
            conn_health_checks=True,
        )

    if pooled_url:
        return dj_database_url.parse(
            pooled_url,
            conn_max_age=300,
            conn_health_checks=True,
            disable_server_side_cursors=True,
        )

    return dj_database_url.parse(f"sqlite:///{BASE_DIR / 'db.sqlite3'}")


def build_storages_config(env: Mapping[str, str] | None = None) -> dict:
    """Configure Neon Object Storage (path-style S3) + WhiteNoise staticfiles."""
    env = env if env is not None else os.environ
    bucket_name = (
        env.get("NEON_S3_BUCKET_NAME") or env.get("AWS_STORAGE_BUCKET_NAME") or ""
    ).strip()

    if bucket_name:
        default_storage = {
            "BACKEND": "storages.backends.s3.S3Storage",
            "OPTIONS": {
                "access_key": (
                    env.get("NEON_S3_ACCESS_KEY_ID")
                    or env.get("AWS_ACCESS_KEY_ID")
                    or ""
                ).strip(),
                "secret_key": (
                    env.get("NEON_S3_SECRET_ACCESS_KEY")
                    or env.get("AWS_SECRET_ACCESS_KEY")
                    or ""
                ).strip(),
                "bucket_name": bucket_name,
                "region_name": (
                    env.get("NEON_S3_REGION") or env.get("AWS_REGION") or "ap-southeast-1"
                ).strip(),
                "endpoint_url": (
                    env.get("NEON_S3_ENDPOINT_URL")
                    or env.get("AWS_ENDPOINT_URL_S3")
                    or ""
                ).strip(),
                "addressing_style": "path",
                "signature_version": "s3v4",
                "default_acl": None,
                "querystring_auth": False,
                "object_parameters": {
                    "CacheControl": "public, max-age=31536000, immutable",
                },
            },
        }
    else:
        # Offline/test fallback: keep zero uploads on local disk.
        default_storage = {
            "BACKEND": "django.core.files.storage.InMemoryStorage",
        }

    return {
        "default": default_storage,
        "staticfiles": {
            "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
        },
    }


DATABASES = {"default": build_database_config()}
STORAGES = build_storages_config()
if IS_TESTING and os.getenv("RUN_LIVE_TEST_DB", "").lower() not in {"1", "true", "yes"}:
    DATABASES = {
        "default": dj_database_url.parse(f"sqlite:///{BASE_DIR / 'db.sqlite3'}")
    }
    STORAGES["default"] = {
        "BACKEND": "django.core.files.storage.InMemoryStorage",
    }
if IS_TESTING:
    STORAGES["staticfiles"] = {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    }
    WHITENOISE_USE_FINDERS = True

INSTALLED_APPS = [
    "core",
    "portfolio",
    "telemetry",
    "contact",
    "wagtail.contrib.forms",
    "wagtail.contrib.redirects",
    "wagtail.contrib.settings",
    "wagtail.embeds",
    "wagtail.sites",
    "wagtail.users",
    "wagtail.snippets",
    "wagtail.documents",
    "wagtail.images",
    "wagtail.search",
    "wagtail.admin",
    "wagtail",
    "wagtail.api.v2",
    "modelcluster",
    "taggit",
    "rest_framework",
    "corsheaders",
    "django_q",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

if DATABASES["default"].get("ENGINE") == "django.db.backends.postgresql":
    INSTALLED_APPS.append("django.contrib.postgres")

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "config.middleware.GlobalRateLimitMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "config.middleware.CacheControlMiddleware",
    "wagtail.contrib.redirects.middleware.RedirectMiddleware",
]

ROOT_URLCONF = "config.urls"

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

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
WHITENOISE_MANIFEST_STRICT = not (DEBUG or IS_TESTING)

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Wagtail CMS & API v2
WAGTAIL_SITE_NAME = "Pranav Agarkar Portfolio"
WAGTAILADMIN_BASE_URL = os.getenv("WAGTAILADMIN_BASE_URL", "https://pranavportfolioapi-gza2e7a3ekb2accv.indiasouthcentral-01.azurewebsites.net")
WAGTAILDOCS_SERVE_METHOD = "redirect"
WAGTAILAPI_LIMIT_MAX = 100
WAGTAILIMAGES_EXTENSIONS = ["gif", "jpg", "jpeg", "png", "webp"]
WAGTAILSEARCH_BACKENDS = {
    "default": {
        "BACKEND": "wagtail.search.backends.database",
    }
}

# CORS & CSRF
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ALLOWED_ORIGINS",
        "https://agarkar.tech,https://agarkarportfolio.pythonanywhere.com,http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173",
    ).split(",")
    if origin.strip()
]
CORS_URLS_REGEX = r"^/api/.*$"
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CSRF_TRUSTED_ORIGINS",
        "https://api.agarkar.tech,https://agarkarportfolio.pythonanywhere.com,https://agarkar.tech,https://pranavportfolioapi-gza2e7a3ekb2accv.indiasouthcentral-01.azurewebsites.net",
    ).split(",")
    if origin.strip()
]

# Rate Limiting & DRF
RATE_LIMIT_ENABLED = os.getenv("RATE_LIMIT_ENABLED", "True").lower() in {"1", "true", "yes"}
GLOBAL_RATE_LIMIT = os.getenv("GLOBAL_RATE_LIMIT", "240/minute")
ADMIN_LOGIN_RATE_LIMIT = os.getenv("ADMIN_LOGIN_RATE_LIMIT", "10/minute")

REST_FRAMEWORK = {
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": os.getenv("DRF_ANON_THROTTLE_RATE", "120/minute"),
        "contact": os.getenv("CONTACT_THROTTLE_RATE", "5/hour"),
    },
    "NUM_PROXIES": int(os.getenv("DRF_NUM_PROXIES", "1")),
}

# Django-Q2 (ORM broker on Neon PostgreSQL)
Q_CLUSTER = {
    "name": "portfolio-q2",
    "orm": "default",
    "workers": int(os.getenv("Q2_WORKERS", "2")),
    "timeout": 60,
    "retry": 120,
    "queue_limit": 50,
    "bulk": 10,
    "catch_up": False,
}

if not DEBUG and not IS_TESTING:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
