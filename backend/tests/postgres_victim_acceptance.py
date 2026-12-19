"""Verify victim evidence constraints on an isolated PostGIS test volume."""

import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings  # noqa: E402
from django.db import (  # noqa: E402
    DatabaseError,
    IntegrityError,
    connection,
    connections,
    transaction,
)
from django.utils import timezone  # noqa: E402

from apps.identity.models import Membership, Organization  # noqa: E402
from apps.incident_reconciliation.services import open_incident  # noqa: E402
from apps.victim_management.models import Victim, VictimObservation  # noqa: E402


def rejects(write, error=DatabaseError):
    try:
        with transaction.atomic():
            write()
    except error:
        return
    raise AssertionError("PostgreSQL accepted an invalid victim evidence write")


def main():
    assert settings.DB_IDENTITY[0] == "resq_test"
    assert os.environ["RESQ_DB_PURPOSE"] == "runtime"
    member = Membership.objects.select_related("user").get(
        user__login=(
            "m10-dispatcher"
            if settings.OUTBOX_RELEASE_PROFILE == "stage3"
            else "m09-dispatcher"
        ),
        role="dispatcher",
        state="active",
    )
    actor, org = member.user, member.org_id
    incident = open_incident(actor, org, None, uuid4())
    other = Organization.objects.get_or_create(
        code="m09-db-scope", defaults={"display_name": "Synthetic scope fixture"}
    )[0]
    victim = Victim.objects.create(org_id=org, incident=incident, alias="SIM-01")
    data = {
        "org_id": org,
        "victim": victim,
        "observer": actor,
        "observed_at": timezone.now(),
        "observation": "Synthetic observer noted a blue tag",
    }
    note = VictimObservation.objects.create(**data)
    rejects(
        lambda: Victim.objects.create(org=other, incident=incident, alias="SIM-02"),
        IntegrityError,
    )
    rejects(
        lambda: Victim.objects.create(org_id=org, incident=incident, alias=" "),
        IntegrityError,
    )
    rejects(
        lambda: Victim.objects.create(org_id=org, incident_id=uuid4(), alias="SIM-02"),
        IntegrityError,
    )
    rejects(
        lambda: VictimObservation.objects.create(**(data | {"org_id": other.pk})),
        IntegrityError,
    )
    rejects(
        lambda: VictimObservation.objects.create(**(data | {"observation": " "})),
        IntegrityError,
    )
    rejects(
        lambda: VictimObservation.objects.create(**(data | {"observed_at": None})),
        IntegrityError,
    )
    rejects(lambda: Victim.objects.filter(pk=victim.pk).update(alias="Reassigned"))
    rejects(
        lambda: VictimObservation.objects.filter(pk=note.pk).update(
            observation="Overwritten"
        )
    )

    barrier = Barrier(2)

    def create():
        try:
            barrier.wait(timeout=10)
            with transaction.atomic():
                Victim.objects.create(org_id=org, incident=incident, alias="SIM-03")
            return "created"
        except IntegrityError:
            return "conflict"
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(lambda _: create(), range(2))) == ["conflict", "created"]
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT has_table_privilege('victims', 'DELETE'),
                   has_table_privilege('victim_observations', 'TRUNCATE')
            """)
        assert cursor.fetchone() == (False, False)
    assert VictimObservation.objects.get(pk=note.pk).observation == data["observation"]
    print(
        "PASS M09 PostgreSQL scope, duplicate alias, immutable history and runtime privileges"
    )


if __name__ == "__main__":
    main()
