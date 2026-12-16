import os

from common.simulation import UnsafeEnvironment, validate_environment

from .base import *

DB_IDENTITY = validate_environment(os.environ)
SECRET_KEY = os.environ.get("RESQ_SECRET_KEY", "")
password = os.environ.get("RESQ_DB_PASSWORD", "")
host = os.environ.get("RESQ_DB_HOST", "")
if len(SECRET_KEY) < 32 or not password or not host:
    raise UnsafeEnvironment("Required deployment secrets or database host are missing.")
ALLOWED_HOSTS = os.environ.get("RESQ_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
DATABASES = {
    "default": {
        "ENGINE": "common.database",
        "NAME": DB_IDENTITY[0],
        "USER": DB_IDENTITY[1],
        "PASSWORD": password,
        "HOST": host,
        "PORT": os.environ.get("RESQ_DB_PORT", "5432"),
        "OPTIONS": {"connect_timeout": 3},
    }
}
