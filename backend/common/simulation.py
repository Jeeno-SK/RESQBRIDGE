"""Reject ambiguous database targets and live delivery before any I/O."""

from collections.abc import Mapping

ENVIRONMENTS = {
    "development": "resq_dev",
    "test": "resq_test",
    "demonstration": "resq_demo",
    "simulation": "resq_sim",
}


class UnsafeEnvironment(RuntimeError):
    """Configuration is outside the approved synthetic boundary."""


def validate_environment(env: Mapping[str, str]) -> tuple[str, str]:
    name = ENVIRONMENTS.get(env.get("RESQ_ENV", ""))
    purpose = env.get("RESQ_DB_PURPOSE")
    if purpose not in {"runtime", "migration"}:
        raise UnsafeEnvironment("Database role purpose is invalid.")
    expected_role = f"{name}_{purpose}"
    if (
        not name
        or env.get("RESQ_DB_NAME") != name
        or env.get("RESQ_DB_USER") != expected_role
        or env.get("RESQ_DELIVERY_MODE") != "mock"
        or env.get("RESQ_SYNTHETIC_ONLY") != "1"
    ):
        raise UnsafeEnvironment(
            "Environment, database, or delivery settings are unsafe."
        )
    return name, expected_role


def verify_database_identity(cursor, expected: tuple[str, str]) -> None:
    cursor.execute(
        "SELECT current_database(), current_user, session_user, "
        "(SELECT rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication "
        "OR rolbypassrls FROM pg_roles WHERE rolname = current_user)"
    )
    result = cursor.fetchone()
    if result != (expected[0], expected[1], expected[1], False):
        raise UnsafeEnvironment(
            "Database identity or privileges do not match configuration."
        )
