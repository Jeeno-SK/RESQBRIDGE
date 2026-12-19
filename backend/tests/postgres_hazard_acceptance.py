"""Run against the isolated M08 test-profile runtime connection."""

import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings  # noqa: E402
from django.db import DatabaseError, connection, connections, transaction  # noqa: E402
from django.utils import timezone  # noqa: E402

from apps.hazard_intelligence.models import HazardObservation  # noqa: E402
from apps.hazard_intelligence.services import record_hazard, review_hazard  # noqa: E402
from apps.identity.models import Membership  # noqa: E402
from apps.identity.services import Rejected  # noqa: E402
from apps.incident_reconciliation.services import open_incident  # noqa: E402
from apps.security_audit.models import AuditEvent  # noqa: E402
from common.outbox.models import OutboxEvent  # noqa: E402


def main():
    assert settings.DB_IDENTITY[0] == "resq_test"
    assert settings.OUTBOX_RELEASE_PROFILE in {"m08", "stage3"}
    assert os.environ["RESQ_DB_PURPOSE"] == "runtime"
    member = Membership.objects.select_related("user").get(
        user__login=(
            "m10-dispatcher"
            if settings.OUTBOX_RELEASE_PROFILE == "stage3"
            else "m08-dispatcher"
        ),
        role="dispatcher",
        state="active",
    )
    actor, org = member.user, member.org_id
    first = open_incident(actor, org, None, uuid4())
    second = open_incident(actor, org, None, uuid4())
    original = {
        "observed_at": timezone.now(),
        "source": "Synthetic attribution",
        "statement": "Synthetic obstruction",
    }
    row = record_hazard(actor, org, first.pk, original, uuid4())
    barrier = Barrier(2)

    def review(state):
        try:
            barrier.wait(timeout=10)
            review_hazard(actor, org, row.pk, 1, state, uuid4())
            return 200
        except Rejected as error:
            return error.status
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(review, ("reviewed", "disputed"))) == [200, 412]
    row.refresh_from_db()
    assert (
        row.version == 2
        and row.observed_at == original["observed_at"]
        and row.statement == original["statement"]
    )
    assert (
        OutboxEvent.objects.filter(
            aggregate_id=row.pk, event_type="HazardReviewed"
        ).count()
        == 1
    )
    assert (
        AuditEvent.objects.filter(target_id=row.pk, action="hazard_reviewed").count()
        == 1
    )
    for invalid in (
        lambda: HazardObservation.objects.filter(pk=row.pk).update(
            statement="Changed original"
        ),
        lambda: HazardObservation.objects.create(
            org_id=org, incident=second, supersedes=row, **original
        ),
    ):
        try:
            with transaction.atomic():
                invalid()
        except DatabaseError:
            pass
        else:
            raise AssertionError("Database accepted an invalid hazard evidence write")
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT has_table_privilege('hazard_observations', 'DELETE'),
                   has_column_privilege('hazard_observations', 'source', 'UPDATE'),
                   has_column_privilege('hazard_observations', 'reviewed_at', 'UPDATE')
            """)
        assert cursor.fetchone() == (False, False, True)
    print(
        "PASS M08 PostGIS concurrent review, immutable evidence, scoped correction and role privileges"
    )


if __name__ == "__main__":
    main()
