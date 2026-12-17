from apps.security_audit.policy import load_policy

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
INSTALLED_APPS = [
    "common.outbox",
    "apps.identity",
    "apps.security_audit",
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "django.contrib.sessions",
]
AUTH_USER_MODEL = "identity.User"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
MIDDLEWARE = [
    "common.errors.RequestContext",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "apps.security_audit.middleware.RequestProtection",
]
DEBUG = False
USE_TZ = True
TIME_ZONE = "UTC"
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_CONTENT_TYPE_NOSNIFF = True
DATA_UPLOAD_MAX_MEMORY_SIZE = 65536
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

CSRF_FAILURE_VIEW = "common.errors.forbidden"
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {"class": "logging.StreamHandler"},
        "discard": {"class": "logging.NullHandler"},
    },
    "loggers": {
        "resqbridge.http": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
        "django.request": {"handlers": ["discard"], "propagate": False},
        "resqbridge.security": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
        "django.security": {"handlers": ["discard"], "propagate": False},
        "django.security.csrf": {"handlers": ["discard"], "propagate": False},
    },
}

REQUEST_PROTECTION = load_policy({})
