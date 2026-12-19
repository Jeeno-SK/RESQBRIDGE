"""Unit/contract settings only. Integration tests use isolated PostgreSQL."""

from .base import *

SECRET_KEY = "synthetic-test-only-" * 3
ALLOWED_HOSTS = ["testserver"]
DB_IDENTITY = ("resq_test", "resq_test_runtime")
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
