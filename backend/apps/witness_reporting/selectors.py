from datetime import datetime, timedelta

from django.db import connection, models
from django.db.models.expressions import RawSQL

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


def select_match_reports(actor, org_id, anchor, metres, seconds, excluded):
    """Provide the minimum same-organization candidate inputs to M07."""
    if not check_access(actor, org_id, "dispatcher"):
        return Report.objects.none()
    rows = Report.objects.filter(org_id=org_id).exclude(pk__in=excluded)
    if anchor["observed_at"] is not None:
        time = anchor["observed_at"]
        window = timedelta(seconds=seconds)
        first = datetime.min.replace(tzinfo=time.tzinfo)
        last = datetime.max.replace(tzinfo=time.tzinfo)
        earliest = first if time - first < window else time - window
        latest = last if last - time < window else time + window
        rows = rows.filter(
            models.Q(observed_at__range=(earliest, latest))
            | models.Q(observed_at__isnull=True)
        )
    if anchor["point"] is not None and connection.vendor == "postgresql":
        rows = rows.annotate(
            near=RawSQL(
                "ST_DWithin(point, ST_GeogFromText(%s), %s)",
                [anchor["point"], metres],
                output_field=models.BooleanField(),
            ),
            distance_m=RawSQL(
                "ST_Distance(point, ST_GeogFromText(%s))",
                [anchor["point"]],
                output_field=models.FloatField(),
            ),
        ).filter(models.Q(near=True) | models.Q(point__isnull=True))
    else:
        rows = rows.annotate(
            distance_m=models.Value(None, output_field=models.FloatField())
        )
    return rows.order_by("id").values(
        "id",
        "point",
        "accuracy_m",
        "observed_at",
        "location_note",
        "hazards",
        "victim_estimate",
        "distance_m",
    )
