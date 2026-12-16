"""Process outbox events using only explicitly supplied in-process handlers."""

from .catalog import event_contract
from .services import apply_consumer, claim_next, fail, finish


def dispatch_one(handlers):
    """Return whether an event was claimed.

    A handler is a transaction-local callback keyed by its catalogued module ID.
    Domain registration belongs to the owning module. M00 ships no handlers.
    """
    event = claim_next()
    if event is None:
        return False
    try:
        contract = event_contract(event.event_type, event.schema_version)
    except ValueError:
        fail(event.id, event.version, permanent=True)
        return True

    try:
        for consumer in contract["authorizedConsumers"]:
            apply_consumer(event.id, event.version, consumer, handlers[consumer])
        finish(event.id, event.version)
    except Exception:
        # The effect transaction rolls back independently. Never store raw errors.
        # If the lease expired, leave the row for the next worker to reclaim.
        if event.lease_until is not None:
            from django.utils import timezone

            if event.lease_until > timezone.now():
                fail(event.id, event.version)
    return True
