"""
Django settings for the Cheap & Best website (config project).

Works in two places without any change:
  * Your laptop  -> python manage.py runserver   (reads backend/.env, DEBUG on)
  * Render       -> gunicorn config.wsgi:application   (reads Render environment variables, DEBUG off)
"""

import os
from pathlib import Path

import dj_database_url
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

# backend/ folder (the one that has manage.py)
BASE_DIR = Path(__file__).resolve().parent.parent

# Load backend/.env on your laptop. On Render there is no .env file,
# so the values come from the Environment Variables you add on Render.
load_dotenv(BASE_DIR / ".env")

# Render sets RENDER=true automatically on its servers.
ON_RENDER = os.environ.get("RENDER", "").lower() == "true"


def env_bool(name, default):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


def env_list(name):
    return [item.strip() for item in os.environ.get(name, "").split(",") if item.strip()]


# ------------------------------------------------------------------
# Security
# ------------------------------------------------------------------
# DEBUG is on for your laptop and off on Render, unless you set DEBUG yourself.
DEBUG = env_bool("DEBUG", not ON_RENDER)

SECRET_KEY = os.environ.get("SECRET_KEY")
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = "django-insecure-local-only-key-change-me"
    else:
        raise ImproperlyConfigured("SECRET_KEY is missing. Add it in Render > Environment.")

ALLOWED_HOSTS = ["127.0.0.1", "localhost", ".onrender.com"]
RENDER_EXTERNAL_HOSTNAME = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
# Later, for the salon's own domain, add on Render:
#   ALLOWED_HOSTS = cheapandbestwomensalon.in,www.cheapandbestwomensalon.in
ALLOWED_HOSTS += env_list("ALLOWED_HOSTS")

CSRF_TRUSTED_ORIGINS = ["https://*.onrender.com"]
CSRF_TRUSTED_ORIGINS += ["https://" + host for host in env_list("ALLOWED_HOSTS")]

# SEO: the one real address of the website. Set this on Render ONLY after the domain
# opens correctly:  CANONICAL_HOST = cheapandbestwomensalon.in
# Then the onrender.com and www addresses send visitors to it (permanent redirect).
CANONICAL_HOST = os.environ.get("CANONICAL_HOST", "").strip()


# ------------------------------------------------------------------
# Application definition
# ------------------------------------------------------------------
# The public website only READS content. No login, sessions or Django admin here
# (the admin dashboard is a separate project), so it never needs to write to the database.
INSTALLED_APPS = [
    "django.contrib.staticfiles",
    "main",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "main.middleware.CanonicalHostMiddleware",       # onrender.com / www  ->  cheapandbestwomensalon.in
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# ------------------------------------------------------------------
# Database
# ------------------------------------------------------------------
# Supabase PostgreSQL (Session pooler). The full connection string lives ONLY in
# backend/.env on your laptop and in Render > Environment, never on GitHub:
#   DATABASE_URL=postgresql://postgres.<project-ref>:<password>@aws-...pooler.supabase.com:5432/postgres
# The website code only READS services and reviews (see main/models.py).
DATABASE_URL = os.environ.get("DATABASE_URL")
if not DATABASE_URL:
    raise ImproperlyConfigured(
        "DATABASE_URL is missing. Add the Supabase Session pooler connection string "
        "to backend/.env (laptop) or Render > Environment (live site)."
    )

DATABASES = {
    "default": dj_database_url.parse(
        DATABASE_URL,
        conn_max_age=60,            # reuse a connection for up to 60 seconds
        conn_health_checks=True,    # reconnect automatically if Supabase closed it
        ssl_require=True,           # always encrypted
    )
}
DATABASES["default"].setdefault("OPTIONS", {})["connect_timeout"] = 5   # never hang if Supabase is slow


# ------------------------------------------------------------------
# Language and time
# ------------------------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True


# ------------------------------------------------------------------
# Static files (served by WhiteNoise on Render)
# ------------------------------------------------------------------
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"          # collectstatic copies files here
STATICFILES_DIRS = [BASE_DIR / "static"] if (BASE_DIR / "static").is_dir() else []

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}


# ------------------------------------------------------------------
# HTTPS behind Render's proxy
# ------------------------------------------------------------------
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Content is read fresh on every visit (see main/content.py), so dashboard changes show instantly.
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "cb-site"}}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {"main": {"handlers": ["console"], "level": "WARNING"}},
}
