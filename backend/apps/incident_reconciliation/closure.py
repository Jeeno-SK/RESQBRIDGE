from apps.identity.services import Rejected

_assignment_check = None


def register_assignment_check(check):
    global _assignment_check
    _assignment_check = check


def require_no_open_assignments(actor, org, incident_id):
    allowed = _assignment_check(actor, org, incident_id) if _assignment_check else None
    if allowed is False:
        raise Rejected(409, "open_assignments")
    if allowed is not True:
        raise Rejected(409, "assignment_check_unavailable")
