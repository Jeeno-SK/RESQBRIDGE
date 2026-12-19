from django.db import transaction

from apps.identity.services import Rejected

from .events import record_victim_evidence
from .models import Victim, VictimObservation
from .permissions import authorize_incident


@transaction.atomic
def register_victim(actor, incident_id, alias, requested_org, correlation):
    incident = authorize_incident(actor, incident_id, requested_org, write=True)
    row = Victim.objects.create(org_id=incident.org_id, incident=incident, alias=alias)
    record_victim_evidence(row, actor, correlation)
    return row


@transaction.atomic
def append_observation(
    actor, identifier, incident_id, observed_at, observation, requested_org, correlation
):
    incident = authorize_incident(actor, incident_id, requested_org, write=True)
    victim = Victim.objects.filter(
        pk=identifier, incident=incident, org_id=incident.org_id
    ).first()
    if victim is None:
        raise Rejected(404, "not_found")
    row = VictimObservation.objects.create(
        org_id=incident.org_id,
        victim=victim,
        observer=actor,
        observed_at=observed_at,
        observation=observation,
    )
    record_victim_evidence(row, actor, correlation, observation=True)
    return row
