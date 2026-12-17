from apps.identity.views import endpoint, page, scope

from .models import AuditEvent, SecurityEvent


def select_history(request, user, model):
    org = scope(request, user, role="auditor")
    rows = model.objects.filter(org_id=org)
    return page(
        request,
        rows,
        f"{model._meta.db_table}:{user.pk}:{org}",
        lambda row: {
            "id": str(row.pk),
            "created_at": row.created_at.isoformat(),
            "action": row.action,
            "correlation_id": str(row.correlation_id),
            "outcome": row.outcome,
        },
    )


@endpoint(("GET",))
def audit_events(request, user):
    return select_history(request, user, AuditEvent)


@endpoint(("GET",))
def security_events(request, user):
    return select_history(request, user, SecurityEvent)
