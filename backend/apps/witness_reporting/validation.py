import base64
import binascii
import json
import math
import re
from datetime import UTC
from decimal import Decimal

from django.utils.dateparse import parse_datetime

from apps.identity.services import Rejected
from apps.identity.views import body, parse_id


def proof_bytes(value):
    if not value or not re.fullmatch(r"[A-Za-z0-9_-]{43}", value):
        return None
    try:
        decoded = base64.urlsafe_b64decode(value + "=")
    except (ValueError, binascii.Error):
        return None
    if base64.urlsafe_b64encode(decoded).decode("ascii").rstrip("=") != value:
        return None
    return decoded


def text(value):
    return (
        isinstance(value, str)
        and bool(value.strip())
        and len(value) <= 4000
        and all(
            (ord(char) >= 32 or char in "\n\r\t") and not 0xD800 <= ord(char) <= 0xDFFF
            for char in value
        )
    )


def integer(value):
    return type(value) is int and 0 <= value <= 2147483647


def point(value):
    return (
        isinstance(value, list)
        and len(value) == 2
        and all(
            type(coordinate) in (int, float) and -bound <= coordinate <= bound
            for coordinate, bound in zip(value, (180, 90), strict=True)
        )
    )


def observed(value):
    if not isinstance(value, str):
        return False
    parsed = parse_datetime(value)
    return parsed is not None and parsed.utcoffset() is not None


def submission(request):
    try:
        payload = body(
            request,
            {
                "client_uuid": text,
                "description": text,
                "language": lambda value: value in ("en", "ta"),
                "source": lambda value: (
                    value in ("device", "manual", "unknown", "unavailable")
                ),
                "observed_at": observed,
                "victim_estimate": integer,
                "point": point,
                "accuracy_m": lambda value: integer(value) and value <= 99999999,
                "location_note": text,
                "hazards": text,
            },
            ("client_uuid", "description", "language", "source"),
        )
    except ValueError as error:
        raise Rejected(422, "invalid_observation") from error
    if "accuracy_m" in payload and "point" not in payload:
        raise Rejected(422, "accuracy_requires_point")
    payload["client_uuid"] = parse_id(payload["client_uuid"])
    if "point" in payload:
        x, y = (float(value) or 0.0 for value in payload["point"])
        if not all(map(math.isfinite, (x, y))):
            raise Rejected(422, "invalid_point")
        payload["point"] = f"POINT({x} {y})"
    if "observed_at" in payload:
        payload["observed_at"] = parse_datetime(payload["observed_at"]).astimezone(UTC)
    if "accuracy_m" in payload:
        payload["accuracy_m"] = Decimal(payload["accuracy_m"])
    for field in ("description", "location_note", "hazards"):
        if field in payload:
            payload[field] = payload[field].strip()
    return payload


def canonical(values):
    return json.dumps(values, sort_keys=True, separators=(",", ":"), default=str)
