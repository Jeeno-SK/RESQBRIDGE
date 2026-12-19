import json
import re
from ipaddress import ip_address, ip_network

from django.core.exceptions import ImproperlyConfigured

DEFAULTS = {
    "default": {"source": 120, "actor": 90, "organization": 60},
    "session:POST": {"source": 15, "actor": 10, "organization": 10},
    "csrf:GET": {"source": 60, "actor": 45, "organization": 45},
}
ROUTES = {
    "csrf",
    "session",
    "organizations",
    "memberships",
    "membership",
    "account",
    "reports",
    "receipt_access",
    "receipt_rotate",
    "report_addenda",
    "report_attachment",
    "location_observations",
    "location_observation",
    "location_resolutions",
    "incidents",
    "incident",
    "incident_candidates",
    "match_candidate",
    "incident_links",
    "incident_unlink",
    "dispatch_queue",
    "messages",
    "resources",
    "resource",
    "resource_history",
    "assignments",
    "assignment",
    "message_attempts",
    "message_retry",
    "message_acknowledge",
    "dispatch_timeline",
    "dispatch_provenance",
    "dispatch_decisions",
    "audit_events",
    "security_events",
}


def load_allowed_hosts(environ):
    hosts = environ.get("RESQ_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
    labels = re.compile(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?")
    for host in hosts:
        if host.startswith("[") and host.endswith("]"):
            try:
                if ip_address(host[1:-1]).version == 6:
                    continue
            except ValueError:
                pass
        if len(host) > 253 or not all(
            labels.fullmatch(label) for label in host.split(".")
        ):
            raise ImproperlyConfigured("Invalid explicit allowed host policy.")
    return hosts


def load_policy(environ):
    try:
        raw = json.loads(environ.get("RESQ_RATE_BUDGETS", "{}"))
        if not isinstance(raw, dict):
            raise ValueError
        budgets = DEFAULTS | raw
        for route, budget in budgets.items():
            if route != "default":
                name, method = route.split(":")
                if name not in ROUTES or method not in {
                    "GET",
                    "POST",
                    "PATCH",
                    "DELETE",
                }:
                    raise ValueError
            if not isinstance(budget, dict) or set(budget) != {
                "source",
                "actor",
                "organization",
            }:
                raise ValueError
            if any(
                type(limit) is not int or not 1 <= limit <= 10000
                for limit in budget.values()
            ):
                raise ValueError
        window = int(environ.get("RESQ_RATE_WINDOW_SECONDS", "60"))
        if not 1 <= window <= 3600:
            raise ValueError
        trusted = tuple(
            ip_network(item.strip())
            for item in environ.get("RESQ_TRUSTED_PROXIES", "").split(",")
            if item.strip()
        )
        if any(network.prefixlen == 0 for network in trusted):
            raise ValueError
        return budgets, window, trusted
    except (TypeError, ValueError) as error:
        raise ImproperlyConfigured("Invalid request protection policy.") from error


def trusted_tls(request, trusted):
    if request.headers.get("X-Forwarded-Proto") != "https":
        return False
    try:
        peer = ip_address(request.META["REMOTE_ADDR"])
    except (KeyError, ValueError):
        return False
    return any(peer in network for network in trusted)


def trusted_source(request, trusted):
    peer = ip_address(request.META["REMOTE_ADDR"])
    if not any(peer in network for network in trusted):
        return str(peer)
    forwarded = request.headers.get("X-Forwarded-For", "")
    if not forwarded or len(forwarded) > 512:
        raise ValueError("Missing or invalid trusted source.")
    chain = [ip_address(item.strip()) for item in forwarded.split(",")]
    for hop in reversed(chain):
        if not any(hop in network for network in trusted):
            return str(hop)
    raise ValueError("No client source in trusted chain.")
