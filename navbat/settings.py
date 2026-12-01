import os
from pathlib import Path
from urllib.parse import urlsplit

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent
DEBUG = os.getenv("NAVBAT_DEBUG", "1") == "1"
SECRET_KEY = os.getenv("NAVBAT_SECRET_KEY", "")
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured("Set NAVBAT_SECRET_KEY when NAVBAT_DEBUG=0.")
    SECRET_KEY = "django-insecure-navbat-local-development-only"

CONTACT_EMAIL = os.getenv("NAVBAT_CONTACT_EMAIL", "")
TRUST_PROXY = os.getenv("NAVBAT_TRUST_PROXY") == "1"
PUBLIC_ORIGIN = os.getenv("NAVBAT_PUBLIC_ORIGIN", "").rstrip("/")
if PUBLIC_ORIGIN:
    origin = urlsplit(PUBLIC_ORIGIN)
    if origin.scheme not in {"http", "https"} or not origin.hostname or any(
        (origin.username, origin.password, origin.path, origin.query, origin.fragment)
    ):
        raise ImproperlyConfigured("NAVBAT_PUBLIC_ORIGIN must be an HTTP(S) origin.")
ALLOWED_HOSTS = os.getenv("NAVBAT_ALLOWED_HOSTS", "localhost,127.0.0.1,[::1]").split(",")
if PUBLIC_ORIGIN and origin.hostname not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(origin.hostname)
CSRF_TRUSTED_ORIGINS = [PUBLIC_ORIGIN] if PUBLIC_ORIGIN else []

ROOT_URLCONF = "navbat.urls"
WSGI_APPLICATION = "navbat.wsgi.application"
INSTALLED_APPS = [
    "navbat.platform_config.PlatformAdminConfig", "django.contrib.auth", "django.contrib.contenttypes",
    "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles",
    "navbat",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
        "navbat.locale.context",
    ]},
}]
DATABASES = {"default": {
    "ENGINE": "django.db.backends.sqlite3",
    "NAME": os.getenv("NAVBAT_DB", str(BASE_DIR / "db.sqlite3")),
    "OPTIONS": {"timeout": 15, "transaction_mode": "IMMEDIATE"},
}}
# Local development can use Django's own static server.
if not DEBUG or os.getenv("NAVBAT_WHITE_NOISE") == "1":
    MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LANGUAGE_CODE = "en"
TIME_ZONE = "Asia/Samarkand"
USE_TZ = True
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "dashboard"
SESSION_COOKIE_AGE = 60 * 60 * 12
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_SSL_REDIRECT = not DEBUG
SECURE_HSTS_SECONDS = 86400 if not DEBUG else 0
SECURE_REFERRER_POLICY = "same-origin"
if TRUST_PROXY:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
X_FRAME_OPTIONS = "DENY"
