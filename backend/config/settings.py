import os

from apps.incident_reconciliation.policy import match_limits
from apps.security_audit.policy import load_allowed_hosts, load_policy
from apps.witness_reporting.policy import receipt_hours
from common.simulation import UnsafeEnvironment, validate_environment

from .base import *

DB_IDENTITY = validate_environment(os.environ)
SECRET_KEY = os.environ.get("RESQ_SECRET_KEY", "")
password = os.environ.get("RESQ_DB_PASSWORD", "")
host = os.environ.get("RESQ_DB_HOST", "")
if len(SECRET_KEY) < 32 or not password or not host:
    raise UnsafeEnvironment("Required deployment secrets or database host are missing.")
ALLOWED_HOSTS = load_allowed_hosts(os.environ)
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

REQUEST_PROTECTION = load_policy(os.environ)

RECEIPT_HOURS = receipt_hours(os.environ)
INCIDENT_MATCH_LIMITS = match_limits(os.environ)

OUTBOX_RELEASE_PROFILE = os.environ.get("RESQ_RELEASE_PROFILE", "full")
if OUTBOX_RELEASE_PROFILE not in {"mvp", "m05", "m08", "m09", "m10", "stage3", "full"}:
    raise UnsafeEnvironment("Unsupported outbox release profile.")

GUIDANCE_PUBLISHER_CODE = os.environ.get("RESQ_GUIDANCE_PUBLISHER_CODE", "").strip()
