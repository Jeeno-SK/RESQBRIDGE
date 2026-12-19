"""Resolve release-profile obligations from the event catalog."""

from .catalog import _contracts, event_contract

DELIVERY = "MessageDeliveryChanged"
M15 = "M15"


def consumer_obligations(name, version, profile):
    if profile not in {"mvp", "m05", "m08", "m09", "m10", "stage3", "stage3", "full"}:
        raise ValueError("Unsupported outbox release profile.")
    consumers = event_contract(name, version)["authorizedConsumers"]
    if name == DELIVERY:
        if M15 not in consumers:
            raise ValueError("M15 deferral is absent from the catalog.")
        if profile in {"mvp", "m05", "m08", "m09", "m10", "stage3", "stage3"}:
            return [consumer for consumer in consumers if consumer != M15]
    return list(consumers)


def validate_handlers(profile, handlers):
    known = set()
    required = set()
    for (name, version), contract in _contracts().items():
        known.update(contract["authorizedConsumers"])
        required.update(consumer_obligations(name, version, profile))
    if set(handlers) - known or any(
        not callable(handler) for handler in handlers.values()
    ):
        raise ValueError("Invalid outbox consumer handler configuration.")
    if required - handlers.keys():
        raise ValueError("Missing enabled mandatory outbox handler.")
