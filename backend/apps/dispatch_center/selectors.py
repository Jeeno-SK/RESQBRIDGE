from apps.identity.selectors import check_access
from apps.incident_reconciliation.services import incident_in_scope

from .models import DispatchDecision


def select_decision_incident_state(actor, org, incident_id, decision_id):
    if not check_access(actor, org, "dispatcher"):
        return None
    if not DispatchDecision.objects.filter(
        pk=decision_id, org_id=org, incident_id=incident_id, incident__org_id=org
    ).exists():
        return None
    return incident_in_scope(org, incident_id).state


def select_assignment_decision(actor, org, decision_id):
    if not check_access(actor, org, "dispatcher"):
        return None
    return (
        DispatchDecision.objects.select_related("incident")
        .filter(pk=decision_id, org_id=org, incident__org_id=org)
        .first()
    )
