import json
from functools import lru_cache
from pathlib import Path
from uuid import UUID


@lru_cache
def _contracts():
    path = Path(__file__).resolve().parents[3] / "contracts/events/event-catalog.json"
    return {
        (entry["name"], entry["version"]): entry
        for entry in json.loads(path.read_text(encoding="utf-8"))["events"]
    }


def event_contract(name, version):
    try:
        return _contracts()[name, version]
    except KeyError as exc:
        raise ValueError("Unsupported event contract.") from exc


def validate_event(name, version, aggregate_type, aggregate_id, scope_org, payload):
    contract = event_contract(name, version)
    if aggregate_type != contract["aggregateType"]:
        raise ValueError("Unexpected event aggregate.")
    scoped = contract["organizationScope"] == "required"
    if scoped != (scope_org is not None):
        raise ValueError("Invalid organization scope.")
    if scoped:
        UUID(str(scope_org))
    schema = contract["payloadSchema"]
    if set(payload) != set(schema["required"]):
        raise ValueError("Unexpected event payload fields.")
    for field, spec in schema["properties"].items():
        value = payload[field]
        if spec.get("format") == "uuid" and (
            not isinstance(value, str) or UUID(value) != UUID(str(aggregate_id))
        ):
            raise ValueError("Unexpected aggregate reference.")
        if "enum" in spec and value not in spec["enum"]:
            raise ValueError("Unexpected event value.")
