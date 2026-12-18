import json
from math import asin, cos, radians, sin, sqrt

from django.conf import settings

from apps.location_resolution.selectors import coordinates, select_resolution
from apps.witness_reporting.selectors import select_match_reports, select_review_report

from .models import MatchCandidate

METHOD = "bounded-location-time-v1"
EVIDENCE_FIELDS = ("location_note", "hazards", "victim_estimate")


def distance_between(left, right):
    x, y = map(radians, coordinates(left))
    cx, cy = map(radians, coordinates(right))
    value = sin((cy - y) / 2) ** 2 + cos(y) * cos(cy) * sin((cx - x) / 2) ** 2
    return 12_742_017.6 * asin(sqrt(min(1, value)))


def compare(anchor, report, metres, seconds):
    distance = report["distance_m"]
    if distance is None and anchor["point"] is not None and report["point"] is not None:
        distance = distance_between(anchor["point"], report["point"])
    elapsed = None
    if anchor["observed_at"] is not None and report["observed_at"] is not None:
        elapsed = abs((anchor["observed_at"] - report["observed_at"]).total_seconds())
    if (distance is not None and distance > metres) or (
        elapsed is not None and elapsed > seconds
    ):
        return None

    conflicts = []
    agreements = []
    for key in EVIDENCE_FIELDS:
        left, right = anchor[key], report[key]
        if isinstance(left, str):
            left = " ".join(left.casefold().split())
        if isinstance(right, str):
            right = " ".join(right.casefold().split())
        if left is not None and right is not None:
            (agreements if left == right else conflicts).append(key)

    missing = [
        key
        for key, value in (("coordinates", distance), ("timestamp", elapsed))
        if value is None
    ]
    # A partial match needs affirmative road/location or hazard evidence.
    if missing and (
        len(missing) == 2 or not {"location_note", "hazards"}.intersection(agreements)
    ):
        return None
    anchor_accuracy = anchor["accuracy_m"]
    report_accuracy = report["accuracy_m"]
    overlap = (
        None
        if distance is None or anchor_accuracy is None or report_accuracy is None
        else distance <= float(anchor_accuracy) + float(report_accuracy)
    )
    if overlap is False:
        conflicts.append("coordinates")
    return {
        "anchor_report_id": str(anchor["id"]),
        "anchor_resolution_id": anchor.get("resolution_id"),
        "distance_m": None if distance is None else round(distance, 2),
        "time_difference_s": elapsed,
        "distance_limit_m": metres,
        "time_limit_s": seconds,
        "anchor_accuracy_m": None
        if anchor_accuracy is None
        else float(anchor_accuracy),
        "report_accuracy_m": None
        if report_accuracy is None
        else float(report_accuracy),
        "uncertainty_overlap": overlap,
        "agreements": agreements,
        "conflicts": conflicts,
        "missing": missing,
        "manual_review": True,
    }


def generate_candidates(incident, actor):
    """Run under the incident lock from an authorized write command."""
    metres, seconds = settings.INCIDENT_MATCH_LIMITS
    active = incident.reportlink_set.filter(unlinked_at__isnull=True)
    anchors = list(
        active.order_by("created_at", "id").values_list("report_id", flat=True)
    )
    resolution = None
    if incident.resolution_id:
        resolution = select_resolution(actor, incident.org_id, incident.resolution_id)
        if resolution:
            anchor_id = incident.resolution.observation.report_id
            anchors = [
                anchor_id,
                *(identifier for identifier in anchors if identifier != anchor_id),
            ]
    excluded = set(anchors)
    excluded.update(incident.matchcandidate_set.values_list("report_id", flat=True))
    for identifier in anchors:
        anchor = select_review_report(actor, incident.org_id, identifier)
        if anchor is None:
            continue
        if resolution and str(identifier) == resolution["report_id"]:
            point = resolution["point"]
            anchor["point"] = None if point is None else f"POINT({point[0]} {point[1]})"
            anchor["accuracy_m"] = resolution["accuracy_m"]
            anchor["resolution_id"] = resolution["id"]
        if anchor["point"] is None and anchor["observed_at"] is None:
            continue
        for report in select_match_reports(
            actor, incident.org_id, anchor, metres, seconds, excluded
        ).iterator():
            if report["id"] in excluded:
                continue
            basis = compare(anchor, report, metres, seconds)
            if basis is not None:
                MatchCandidate.objects.create(
                    org_id=incident.org_id,
                    incident=incident,
                    report_id=report["id"],
                    basis=json.dumps(basis, sort_keys=True),
                    method_version=METHOD,
                )
                excluded.add(report["id"])
