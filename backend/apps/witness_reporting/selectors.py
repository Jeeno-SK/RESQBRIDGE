from apps.identity.selectors import check_access

from .models import Report


def select_review_report(actor, org_id, report_id):
    """Single-tenant dispatcher projection for later domain review."""

    if not check_access(actor, org_id, "dispatcher"):
        return None
    return (
        Report.objects.filter(org_id=org_id, pk=report_id)
        .values(
            "id",
            "org_id",
            "created_at",
            "description",
            "language",
            "observed_at",
            "victim_estimate",
            "point",
            "accuracy_m",
            "source",
            "location_note",
            "hazards",
        )
        .first()
    )
