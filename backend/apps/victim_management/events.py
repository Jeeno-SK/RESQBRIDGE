from common.audit import record_audit
from common.outbox.services import append_outbox


def record_victim_evidence(row, actor, correlation, *, observation=False):
    action = "victim_observation_added" if observation else "victim_recorded"
    event = "ObservationAdded" if observation else "VictimRecorded"
    field = "observation_id" if observation else "victim_id"
    aggregate = "victim_observations" if observation else "victims"
    record_audit(
        action=action,
        target_id=row.pk,
        actor_id=actor.pk,
        org_id=row.org_id,
        correlation_id=correlation,
    )
    append_outbox(
        event_type=event,
        schema_version=1,
        aggregate_type=aggregate,
        aggregate_id=row.pk,
        scope_org=row.org_id,
        correlation_id=correlation,
        payload={field: str(row.pk)},
    )
