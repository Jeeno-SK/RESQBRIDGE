from django.conf import settings
from django.db import connection, transaction
from django.utils import timezone
from django.utils.crypto import salted_hmac


class RateExceeded(Exception):
    def __init__(self, retry_after):
        self.retry_after = retry_after


@transaction.atomic
def apply_limits(route, source, actor_id, org_id):
    budgets, window, _ = settings.REQUEST_PROTECTION
    limits = budgets.get(route, budgets["default"])
    now = int(timezone.now().timestamp())
    end = (now // window + 1) * window
    buckets = [("source", source)]
    if actor_id:
        buckets.append(("actor", actor_id))
    if org_id:
        buckets.append(("organization", org_id))

    with connection.cursor() as cursor:
        for dimension, value in sorted(buckets):
            key = salted_hmac(
                "resqbridge.rate", f"{route}:{dimension}:{value}", algorithm="sha256"
            ).hexdigest()
            cursor.execute(
                """
                INSERT INTO security_rate_counters (key, window_end, count)
                VALUES (%s, %s, 1)
                ON CONFLICT (key) DO UPDATE SET
                    count = CASE WHEN security_rate_counters.window_end <= %s
                            THEN 1 ELSE security_rate_counters.count + 1 END,
                    window_end = CASE WHEN security_rate_counters.window_end <= %s
                                 THEN EXCLUDED.window_end ELSE security_rate_counters.window_end END
                WHERE security_rate_counters.window_end <= %s OR security_rate_counters.count < %s
                RETURNING count
                """,
                [key, end, now, now, now, limits[dimension]],
            )
            if cursor.fetchone() is None:
                raise RateExceeded(end - now)
