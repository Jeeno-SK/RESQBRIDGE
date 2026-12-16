from unittest.mock import Mock

import pytest

from common.simulation import (
    UnsafeEnvironment,
    validate_environment,
    verify_database_identity,
)


def valid_environment():
    return {
        "RESQ_ENV": "test",
        "RESQ_DB_NAME": "resq_test",
        "RESQ_DB_USER": "resq_test_runtime",
        "RESQ_DB_PURPOSE": "runtime",
        "RESQ_DELIVERY_MODE": "mock",
        "RESQ_SYNTHETIC_ONLY": "1",
    }


def test_valid_boundary():
    assert validate_environment(valid_environment()) == (
        "resq_test",
        "resq_test_runtime",
    )


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("RESQ_DB_NAME", "resq_demo"),
        ("RESQ_DB_USER", "bootstrap"),
        ("RESQ_DB_PURPOSE", ""),
        ("RESQ_ENV", "production"),
        ("RESQ_DELIVERY_MODE", "real"),
        ("RESQ_SYNTHETIC_ONLY", "0"),
    ],
)
def test_mismatches_fail_closed(key, value):
    with pytest.raises(UnsafeEnvironment):
        validate_environment(valid_environment() | {key: value})


@pytest.mark.parametrize(
    "actual",
    [
        ("resq_demo", "resq_test_runtime", "resq_test_runtime", False),
        ("resq_test", "resq_test_runtime", "bootstrap", False),
        ("resq_test", "resq_test_runtime", "resq_test_runtime", True),
    ],
)
def test_connected_target_must_match(actual):
    cursor = Mock()
    cursor.fetchone.return_value = actual
    with pytest.raises(UnsafeEnvironment):
        verify_database_identity(cursor, ("resq_test", "resq_test_runtime"))
