"""Run M05 concurrent replay and privilege checks on isolated PostGIS."""

import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings  # noqa: E402
from django.db import connection, connections  # noqa: E402

from apps.identity.models import Organization  # noqa: E402
from apps.offline_sync.models import IdempotencyRecord  # noqa: E402
from apps.offline_sync.services import replay  # noqa: E402
from apps.security_audit.models import AuditEvent  # noqa: E402
from apps.witness_reporting.models import Report  # noqa: E402
from common.outbox.models import OutboxEvent  # noqa: E402


def main():
    assert settings.OUTBOX_RELEASE_PROFILE in {"m05", "stage3"}
    assert settings.DB_IDENTITY[0] == "resq_test"
    assert os.environ["RESQ_DB_PURPOSE"] == "runtime"
    org = Organization.objects.get(intake=True)
    client_uuid = uuid4()
    payload = {
        "client_uuid": client_uuid,
        "description": "Synthetic concurrent replay",
        "source": "unknown",
        "language": "en",
    }
    proof = os.urandom(32)
    barrier = Barrier(2)

    def submit():
        try:
            barrier.wait(timeout=10)
            return replay(org.pk, None, payload, proof, uuid4()).pk
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        first, second = list(pool.map(lambda _: submit(), range(2)))
    assert first == second
    assert Report.objects.filter(org=org, client_uuid=client_uuid).count() == 1
    assert (
        IdempotencyRecord.objects.filter(
            org=org, client_uuid=client_uuid, result_id=first, state="complete"
        ).count()
        == 1
    )
    assert (
        AuditEvent.objects.filter(target_id=first, action="report_received").count()
        == 1
    )
    assert (
        OutboxEvent.objects.filter(
            aggregate_id=first, event_type="ReportReceived"
        ).count()
        == 1
    )
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT has_table_privilege('idempotency_records', 'DELETE'),
                   has_column_privilege('idempotency_records', 'fingerprint', 'UPDATE'),
                   has_column_privilege('idempotency_records', 'result_id', 'UPDATE')
            """)
        assert cursor.fetchone() == (False, False, True)
    print(
        "PASS M05 PostGIS concurrent replay, audit/outbox uniqueness and runtime privileges"
    )


if __name__ == "__main__":
    main()
