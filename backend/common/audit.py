from collections.abc import Callable

from django.db import DatabaseError


class AuditUnavailable(DatabaseError):
    """A mandatory audit record could not be persisted."""


_recorder: Callable | None = None


def register_recorder(recorder):
    global _recorder
    _recorder = recorder


def record_audit(**event):
    if _recorder is None:
        raise AuditUnavailable("Mandatory audit recorder unavailable.")
    return _recorder(**event)
