import os
import ssl
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError(
        "DJANGO_SECRET_KEY is required. Copy backend\\.env.example to backend\\.env "
        "and set a private key."
    )

DEBUG = os.getenv("DJANGO_DEBUG", "False").lower() == "true"
ADMIN_URL = os.getenv("ADMIN_URL", "").strip().strip("/")
if ADMIN_URL:
    ADMIN_URL = f"{ADMIN_URL}/"
elif DEBUG:
    ADMIN_URL = "admin/"
else:
    raise RuntimeError("ADMIN_URL is required when DJANGO_DEBUG is False.")

allowed_hosts_setting = os.getenv(
    "DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost" if DEBUG else ""
)
ALLOWED_HOSTS = [
    host.strip() for host in allowed_hosts_setting.split(",") if host.strip()
]
if not DEBUG and not ALLOWED_HOSTS:
    raise RuntimeError("DJANGO_ALLOWED_HOSTS must be set when DJANGO_DEBUG is False.")

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CSRF_TRUSTED_ORIGINS",
        "http://localhost:5173" if DEBUG else "",
    ).split(",")
    if origin.strip()
]
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:5173" if DEBUG else "",
    ).split(",")
    if origin.strip()
]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "corsheaders",
    "accounts",
    "businesses",
    "inventory",
    "customers",
    "sales",
    "expenses",
    "suppliers",
    "dashboard",
    "reports",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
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
ASGI_APPLICATION = "config.asgi.application"

if os.getenv("SMARTBIZ_DB_ENGINE", "mysql").lower() == "sqlite":
    if not DEBUG:
        raise RuntimeError("SQLite is available only in debug/test mode.")
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "test.sqlite3",
        }
    }
else:
    db_config = {
        "NAME": os.getenv("DB_NAME", "smartbiz" if DEBUG else ""),
        "USER": os.getenv("DB_USER", "smartbiz_user" if DEBUG else ""),
        "PASSWORD": os.getenv("DB_PASSWORD", ""),
        "HOST": os.getenv("DB_HOST", "127.0.0.1" if DEBUG else ""),
        "PORT": os.getenv("DB_PORT", "3306" if DEBUG else ""),
    }
    if not DEBUG:
        missing_db_settings = [
            f"DB_{name}"
            for name, value in db_config.items()
            if not value
        ]
        if missing_db_settings:
            raise RuntimeError(
                "Production database settings are required: "
                + ", ".join(missing_db_settings)
            )

    db_options = {"charset": "utf8mb4", "connect_timeout": 10}
    DB_SSL = os.getenv("DB_SSL", "False").lower() in {"true", "1", "yes"}
    if DB_SSL:
        ca_path = os.getenv("DB_SSL_CA", "").strip() or None
        try:
            tls_context = ssl.create_default_context(cafile=ca_path)
        except (OSError, ssl.SSLError) as error:
            raise RuntimeError("DB_SSL_CA must point to a readable CA bundle.") from error
        tls_context.check_hostname = True
        tls_context.verify_mode = ssl.CERT_REQUIRED
        db_options["ssl"] = tls_context
    elif not DEBUG:
        raise RuntimeError("DB_SSL=True is required when DJANGO_DEBUG is False.")

    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            **db_config,
            "OPTIONS": db_options,
            "CONN_MAX_AGE": 60,
            "CONN_HEALTH_CHECKS": True,
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Nairobi"
USE_I18N = True
USE_TZ = True
STATIC_URL = "/static/"
FRONTEND_DIST_DIR = BASE_DIR.parent / "frontend" / "dist"
STATICFILES_DIRS = [FRONTEND_DIST_DIR] if FRONTEND_DIST_DIR.is_dir() else []
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = not DEBUG
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG

if not DEBUG:
    STORAGES = {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
        },
    }

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
}

from datetime import timedelta

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=30),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    "AUTH_HEADER_TYPES": ("Bearer",),
}
