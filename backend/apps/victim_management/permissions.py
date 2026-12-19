from apps.identity.models import Organization
from apps.identity.selectors import check_access
from apps.identity.services import Rejected
from apps.incident_reconciliation.selectors import incident_scope
from apps.incident_reconciliation.services import incident_in_scope
from apps.resource_coordination.selectors import has_current_incident_assignment


def authorize_incident(actor, identifier, requested_org=None, *, write=False):
    org = incident_scope(identifier)
    if org is None or (requested_org is not None and org != requested_org):
        raise Rejected(404, "not_found")
    if write:
        Organization.objects.select_for_update().filter(pk=org, state="active").first()
    if not (
        check_access(actor, org, "dispatcher")
        or has_current_incident_assignment(actor, org, identifier)
    ):
        raise Rejected(404, "not_found")
    return incident_in_scope(org, identifier, for_update=write)
