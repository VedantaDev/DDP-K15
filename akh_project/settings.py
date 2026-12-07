"""
Django settings for akh_project project.
Siap untuk pengembangan lokal (localhost/127.0.0.1) dan deployment PythonAnywhere.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Muat variabel lingkungan dari file .env di root proyek
load_dotenv(BASE_DIR / ".env")


def _parse_csv_env(var_name: str, default: list[str]) -> list[str]:
    raw = os.getenv(var_name, "").strip()
    if not raw:
        return default
    return [item.strip() for item in raw.split(",") if item.strip()]


def _normalize_origin(origin: str) -> str:
    if "://" in origin:
        return origin
    if origin.startswith(("localhost", "127.0.0.1")):
        return f"http://{origin}"
    return f"https://{origin}"


# Core Security & Environment Settings (.env dengan fallback aman untuk lokal)
SECRET_KEY = (
    os.getenv("SECRET_KEY", "").strip()
    or os.getenv("DJANGO_SECRET_KEY", "").strip()
    or "django-insecure-+h%%-idkk_y!1s^^bc@2h9461_$)2smqu(9x9ek!vw#ffuu#-s"
)

_raw_debug = os.getenv("DEBUG", os.getenv("DJANGO_DEBUG", "")).strip()
DEBUG = _raw_debug.lower() in ("1", "true", "yes", "on") if _raw_debug else True

ALLOWED_HOSTS = _parse_csv_env("ALLOWED_HOSTS", ["localhost", "127.0.0.1"])

CSRF_TRUSTED_ORIGINS = [
    _normalize_origin(origin)
    for origin in _parse_csv_env(
        "CSRF_TRUSTED_ORIGINS",
        ["http://localhost:8000", "http://127.0.0.1:8000"],
    )
]

# Dukungan HTTPS reverse proxy di PythonAnywhere (penting agar parameter service CAS & callback Google OAuth memakai https://)
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True


# Application definition

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "hub",
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "allauth.socialaccount.providers.google",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "akh_project.urls"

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
                "hub.context_processors.sso_context",
                "hub.context_processors.i18n_context",
            ],
        },
    },
]

WSGI_APPLICATION = "akh_project.wsgi.application"


# Database

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}


# Password validation

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# Internationalization

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True


# Static & Media Files (Siap untuk collectstatic & mapping tab Web PythonAnywhere)

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"


# Email

MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.console.EmailBackend",
    }
}

DEFAULT_FROM_EMAIL = "noreply@akh-fasilkom.ui.ac.id"


# Custom User Model
AUTH_USER_MODEL = "hub.User"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# Autentikasi Google OAuth 2.0 via django-allauth
AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
]

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "index"
LOGOUT_REDIRECT_URL = "index"

SOCIALACCOUNT_ONLY = True
ACCOUNT_EMAIL_VERIFICATION = "none"
ACCOUNT_LOGOUT_ON_GET = True

SOCIALACCOUNT_AUTO_SIGNUP = True
SOCIALACCOUNT_LOGIN_ON_GET = True
SOCIALACCOUNT_EMAIL_AUTHENTICATION = True
SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT = True
SOCIALACCOUNT_ADAPTER = "hub.adapters.GoogleSocialAccountAdapter"

SOCIALACCOUNT_PROVIDERS = {
    "google": {
        "APP": {
            "client_id": os.getenv("GOOGLE_CLIENT_ID", ""),
            "secret": os.getenv("GOOGLE_CLIENT_SECRET", ""),
            "key": "",
        },
        "SCOPE": [
            "profile",
            "email",
        ],
        "AUTH_PARAMS": {
            "access_type": "online",
            "prompt": "select_account",
        },
    }
}

# Autentikasi SSO UI (CAS 2.0) & Google Apps Script Relay
SSO_UI_CAS_URL = "https://sso.ui.ac.id/cas2"
SSO_RELAY_URL = os.getenv("SSO_RELAY_URL", "").strip()
SSO_RELAY_SECRET = os.getenv("SSO_RELAY_SECRET", "").strip()
SSO_FASILKOM_ONLY = os.getenv("SSO_FASILKOM_ONLY", "True").lower() == "true"
