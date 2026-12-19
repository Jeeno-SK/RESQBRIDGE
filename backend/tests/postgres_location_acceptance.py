"""Verify the M04 migration and location writes on disposable PostGIS."""

import os
import sys
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from uuid import uuid4

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings  # noqa: E402
from django.core.management import call_command  # noqa: E402
from django.db import DatabaseError, connection, connections, transaction  # noqa: E402
from django.db.migrations.executor import MigrationExecutor  # noqa: E402

from apps.identity.models import Membership, Organization, User  # noqa: E402
from apps.location_resolution.models import Observation, Resolution  # noqa: E402
from apps.location_resolution.selectors import select_observation  # noqa: E402
from apps.location_resolution.services import normalize_observation, resolve_location  # noqa: E402
from apps.witness_reporting.models import Report  # noqa: E402
from apps.witness_reporting.services import submit_report  # noqa: E402


def seed_report():
    org = Organization.objects.create(
        code=uuid4().hex, display_name="M04 synthetic", intake=True
    )
    reviewer = User.objects.create_user("m04-" + uuid4().hex, None)
    Membership.objects.create(org=org, user=reviewer, role="dispatcher", state="active")
    report = submit_report(
        org.pk,
        None,
        {
            "client_uuid": uuid4(),
            "description": "Synthetic location",
            "language": "en",
            "source": "device",
            "point": "POINT(80.1 13.1)",
            "accuracy_m": Decimal("13.25"),
        },
        b"A" * 32,
        uuid4(),
    )
    return org, reviewer, report


def rejects(write, sqlstate):
    try:
        with transaction.atomic():
            write()
    except DatabaseError as error:
        assert error.__cause__.sqlstate == sqlstate
    else:
        raise AssertionError(f"Expected database SQLSTATE {sqlstate}")


def check_constraints(observation_id):
    original = Observation.objects.get(pk=observation_id)
    reviewed = Resolution.objects.filter(observation=original).get(revision=1)
    common = (
        ("created_at", None, "23502"),
        ("org_id", None, "23502"),
        ("org_id", uuid4(), "23503"),
        ("point", "POINT EMPTY", "23514"),
        ("accuracy_m", Decimal("-0.01"), "23514"),
        ("accuracy_m", Decimal("100000000"), "22003"),
        ("point", None, "23514"),
    )
    for row, extra in (
        (
            original,
            (
                ("report_id", None, "23502"),
                ("report_id", uuid4(), "23503"),
                ("recorded_by_id", uuid4(), "23503"),
                ("source", None, "23502"),
                ("source", " ", "23514"),
                ("note", " ", "23514"),
            ),
        ),
        (
            reviewed,
            (
                ("observation_id", None, "23502"),
                ("observation_id", uuid4(), "23503"),
                ("reviewer_id", None, "23502"),
                ("reviewer_id", uuid4(), "23503"),
                ("rationale", None, "23502"),
                ("rationale", " ", "23514"),
                ("revision", None, "23502"),
                ("revision", 0, "23514"),
                ("revision", 2, "23505"),
            ),
        ),
    ):
        model = type(row)
        query = model.objects.filter(pk=row.pk)
        for field, value, state in common + extra:
            rejects(lambda: query.update(**{field: value}), state)
        rejects(lambda: row.save(force_insert=True), "23505")


def run(mode):
    assert settings.DB_IDENTITY == ("resq_test", "resq_test_migration")
    assert "location_observations" not in connection.introspection.table_names()
    if mode == "upgrade":
        call_command("bootstrap_m03", verbosity=0)
        assert "location_observations" not in connection.introspection.table_names()
        org, reviewer, report = seed_report()
    call_command("bootstrap_m04", verbosity=0)
    call_command("bootstrap_m04", verbosity=0)
    executor = MigrationExecutor(connection)
    targets = [
        node
        for app in (
            "outbox",
            "identity",
            "security_audit",
            "contenttypes",
            "auth",
            "sessions",
            "witness_reporting",
            "location_resolution",
        )
        for node in executor.loader.graph.leaf_nodes(app)
    ]
    assert not executor.migration_plan(targets)
    if mode == "clean":
        org, reviewer, report = seed_report()
    report.refresh_from_db()
    assert report.point == "POINT(80.1 13.1)" and report.accuracy_m == Decimal("13.25")

    with connection.cursor() as cursor:
        for table in ("location_observations", "location_resolutions"):
            cursor.execute(
                "SELECT type, srid FROM geography_columns WHERE f_table_name = %s",
                [table],
            )
            assert cursor.fetchone() == ("Point", 4326)
            cursor.execute(
                "SELECT indexdef FROM pg_indexes WHERE indexname = %s",
                [f"{table}_geography"],
            )
            assert "USING gist (point)" in cursor.fetchone()[0]
            for privilege, expected in (
                ("SELECT", True),
                ("INSERT", True),
                ("UPDATE", False),
                ("DELETE", False),
                ("TRUNCATE", False),
            ):
                cursor.execute(
                    "SELECT has_table_privilege(%s, %s, %s)",
                    ["resq_test_runtime", table, privilege],
                )
                assert cursor.fetchone() == (expected,)

    def normalize(_):
        try:
            return normalize_observation(
                reviewer, org.pk, report.pk, {"source": "report"}, uuid4()
            ).pk
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=4) as pool:
        identifiers = set(pool.map(normalize, range(8)))
    assert len(identifiers) == 1
    observation_id = identifiers.pop()

    def review(index):
        try:
            return resolve_location(
                reviewer,
                org.pk,
                observation_id,
                {
                    "point": [80.2, 13.2],
                    "accuracy_m": Decimal("99999999.99"),
                    "rationale": f"Synthetic review {index}",
                },
                uuid4(),
            ).revision
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=4) as pool:
        assert set(pool.map(review, range(8))) == set(range(1, 9))
    assert Resolution.objects.filter(observation_id=observation_id).count() == 8
    check_constraints(observation_id)
    result = select_observation(reviewer, org.pk, observation_id)
    assert result["original"]["point"] == result["normalized"]["point"] == [80.1, 13.1]
    assert result["reviewed"]["point"] == [80.2, 13.2]
    assert result["reviewed"]["accuracy_m"] == 99999999.99
    assert Report.objects.get(pk=report.pk).point == "POINT(80.1 13.1)"
    print(
        f"PASS M04 PostgreSQL {mode}: migrations, geography, constraints, privileges, precision and concurrent provenance"
    )


if __name__ == "__main__":
    assert len(sys.argv) == 2 and sys.argv[1] in ("clean", "upgrade")
    run(sys.argv[1])
