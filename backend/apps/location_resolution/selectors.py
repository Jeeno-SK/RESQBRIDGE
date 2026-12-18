from apps.identity.selectors import check_access
from apps.witness_reporting.selectors import select_review_report

from .models import Observation, Resolution


def coordinates(point):
    if point is None:
        return None
    return [float(value) for value in point[point.index("(") + 1 : -1].split()]


def location(point, accuracy_m, source):
    return {
        "point": coordinates(point),
        "accuracy_m": None if accuracy_m is None else float(accuracy_m),
        "source": source,
    }


def observation_result(observation):
    result = {
        "id": str(observation.pk),
        "created_at": observation.created_at.isoformat(),
        "accuracy_m": None
        if observation.accuracy_m is None
        else float(observation.accuracy_m),
        "source": observation.source,
    }
    if observation.observed_at is not None:
        result["observed_at"] = observation.observed_at.isoformat()
    return result


def resolution_result(row, observation):
    if row.point is None:
        source = observation.source if observation.point is None else "unknown"
    else:
        source = (
            observation.source
            if coordinates(row.point) == coordinates(observation.point)
            else "manual"
        )
    return {
        "id": str(row.pk),
        "created_at": row.created_at.isoformat(),
        "observation_id": str(observation.pk),
        "report_id": str(observation.report_id),
        "reviewer_id": str(row.reviewer_id),
        "revision": row.revision,
        "rationale": row.rationale,
        **location(row.point, row.accuracy_m, source),
    }


def select_resolution(actor, org_id, resolution_id):
    if not check_access(actor, org_id, "dispatcher"):
        return None
    row = (
        Resolution.objects.select_related("observation")
        .filter(
            pk=resolution_id,
            org_id=org_id,
            observation__org_id=org_id,
            observation__report__org_id=org_id,
        )
        .first()
    )
    return None if row is None else resolution_result(row, row.observation)


def select_observation(actor, org_id, identifier):
    if not check_access(actor, org_id, "dispatcher"):
        return None
    observation = Observation.objects.filter(pk=identifier, org_id=org_id).first()
    if observation is None:
        return None
    report = select_review_report(actor, org_id, observation.report_id)
    if report is None:
        return None
    latest = (
        Resolution.objects.filter(org_id=org_id, observation=observation)
        .order_by("-revision")
        .first()
    )
    return {
        **observation_result(observation),
        "report_id": str(observation.report_id),
        "recorded_by": str(observation.recorded_by_id)
        if observation.recorded_by_id
        else None,
        "original": location(report["point"], report["accuracy_m"], report["source"])
        | {"note": report["location_note"]},
        "normalized": location(
            observation.point, observation.accuracy_m, observation.source
        )
        | {"note": observation.note},
        "reviewed": None if latest is None else resolution_result(latest, observation),
    }
