from django.db import DatabaseError
from django.db.models import Q

from apps.identity.selectors import check_access

from .models import OPEN, Assignment


def has_current_incident_assignment(actor, org, incident_id):
    """Check the exact accepted responder membership for a downstream owner."""
    return Assignment.objects.filter(
        org_id=org,
        org__state="active",
        decision__org_id=org,
        decision__incident_id=incident_id,
        decision__incident__org_id=org,
        resource__org_id=org,
        responder__org_id=org,
        responder__role="responder",
        responder__state="active",
        responder__user=actor,
        responder__user__is_active=True,
        accepted_by=actor,
        state__in=("accepted", "active"),
    ).exists()


def may_close_incident(actor, org, incident_id):
    try:
        if not check_access(actor, org, "dispatcher"):
            return None
        assignments = Assignment.objects.filter(
            decision__incident_id=incident_id,
            state__in=OPEN,
        )
        if assignments.exclude(
            Q(
                org_id=org,
                decision__org_id=org,
                resource__org_id=org,
                responder__org_id=org,
            )
        ).exists():
            return None
        return not assignments.exists()
    except DatabaseError:
        return None
