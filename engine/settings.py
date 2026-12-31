"""
Django settings for the Bioinformatics on Django project.
"""

import os
import secrets
import sys
from pathlib import Path

import dj_database_url
from django.core.exceptions import ImproperlyConfigured


BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = Path(__file__).resolve().parent


def _load_dotenv(path):
    """Load KEY=VALUE pairs from a local .env file if present. Does not override existing env."""
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        os.environ.setdefault(key, value)


_load_dotenv(BASE_DIR / ".env")

DEBUG = os.environ.get("DEBUG", "").strip().lower() in {"1", "true", "yes", "on"}

def _published_hosts():
    hosts = []
    for name in ("VERCEL_URL", "VERCEL_BRANCH_URL", "VERCEL_PROJECT_PRODUCTION_URL"):
        value = os.environ.get(name, "").strip()
        if not value:
            continue
        host = value.replace("https://", "").replace("http://", "").split("/")[0]
        if host and host not in hosts:
            hosts.append(host)
    # The published runtime may omit VERCEL and VERCEL_URL. The host still
    # forwards the provider address, which is a *.vercel.app name.
    if ".vercel.app" not in hosts:
        hosts.append(".vercel.app")
    return hosts


SECRET_KEY = os.environ.get("SECRET_KEY", "").strip()
if not SECRET_KEY:
    if "test" in sys.argv:
        SECRET_KEY = "test-only-insecure-secret-key"
    else:
        SECRET_KEY = secrets.token_urlsafe(50)

_allowed = os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1")
ALLOWED_HOSTS = [host.strip() for host in _allowed.split(",") if host.strip()]
for host in _published_hosts():
    if host not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(host)
# Published apps are served at <slug>.apps.grok.bot. Allow that suffix only.
if ".apps.grok.bot" not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(".apps.grok.bot")
if not ALLOWED_HOSTS:
    raise ImproperlyConfigured("ALLOWED_HOSTS must list at least one host.")
if "*" in ALLOWED_HOSTS:
    raise ImproperlyConfigured("ALLOWED_HOSTS must not be '*'.")

CSRF_TRUSTED_ORIGINS = []
for host in ALLOWED_HOSTS:
    if host.startswith("."):
        CSRF_TRUSTED_ORIGINS.append(f"https://*{host}")
    elif host not in {"localhost", "127.0.0.1"}:
        CSRF_TRUSTED_ORIGINS.append(f"https://{host}")


INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "hello",
    "Data",
    "ReverseComplement",
    "ComputeGC",
    "ConsensusSequence",
    "BaseDistribution",
    "Transcriber",
    "Translator",
    "HammingDistance",
    "ParamFibo",
    "ParseMotif",
    "ProbabilityDom",
    "FastqSummary",
    "NanoQC",
    "NanoPlot",
    "FastqFilter",
]


MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "engine.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "engine.wsgi.application"


DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

database_url = os.environ.get("DATABASE_URL")
if database_url:
    DATABASES["default"] = dj_database_url.parse(database_url, conn_max_age=500)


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

DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "db"
LOGOUT_REDIRECT_URL = "index"

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True
X_FRAME_OPTIONS = "DENY"

if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    if "test" not in sys.argv:
        SECURE_SSL_REDIRECT = os.environ.get("SECURE_SSL_REDIRECT", "1") not in {
            "0",
            "false",
            "False",
        }
        SECURE_HSTS_SECONDS = 31536000
        SECURE_HSTS_INCLUDE_SUBDOMAINS = True


STATIC_ROOT = PROJECT_ROOT / "staticfiles"
STATIC_URL = "/static/"
STATICFILES_DIRS = [PROJECT_ROOT / "static"]

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}

WHITENOISE_USE_FINDERS = DEBUG
