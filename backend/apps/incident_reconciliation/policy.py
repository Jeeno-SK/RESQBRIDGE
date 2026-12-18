from django.core.exceptions import ImproperlyConfigured

TRANSITIONS = {
    "new": ("under_review", "cancelled"),
    "under_review": ("verified", "dismissed", "cancelled"),
    "verified": ("coordinating", "resolved", "cancelled"),
    "coordinating": ("resolved", "cancelled"),
    "resolved": ("closed",),
    "cancelled": (),
    "dismissed": (),
    "closed": (),
}
CANDIDATE_STATES = ("pending", "accepted", "rejected")
REVIEW_STATES = ("new", "under_review")


def match_limits(environ):
    try:
        metres = int(environ.get("RESQ_MATCH_METRES", "250"))
        minutes = int(environ.get("RESQ_MATCH_MINUTES", "30"))
        if not 1 <= metres <= 10_000 or not 1 <= minutes <= 1440:
            raise ValueError
    except (TypeError, ValueError) as error:
        raise ImproperlyConfigured("Invalid incident matching window.") from error
    return metres, minutes * 60
