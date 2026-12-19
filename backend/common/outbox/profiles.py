"""Resolve release-profile obligations from the event catalog."""

from .catalog import _contracts, event_contract

DELIVERY = "MessageDeliveryChanged"
M15 = "M15"


def consumer_obligations(name, version, profile):
