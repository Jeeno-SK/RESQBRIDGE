from django.db.models import F

from apps.identity.services import Rejected

from .models import Victim, VictimObservation
from .permissions import authorize_incident


def select_victim(actor, identifier, requested_org=None):
    victim = Victim.objects.filter(pk=identifier, incident__org_id=F("org_id")).first()
    if victim is None:
        raise Rejected(404, "not_found")
    authorize_incident(actor, victim.incident_id, requested_org)
    return victim


def select_history(actor, identifier, requested_org=None):
    victim = select_victim(actor, identifier, requested_org)
    return victim, VictimObservation.objects.filter(victim=victim, org_id=victim.org_id)
