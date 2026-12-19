from django.core.exceptions import ImproperlyConfigured


def receipt_hours(environ):
    try:
        hours = int(environ.get("RESQ_RECEIPT_HOURS", "24"))
        if not 1 <= hours <= 168:
            raise ValueError
        return hours
    except (TypeError, ValueError) as error:
        raise ImproperlyConfigured("Invalid receipt lifetime.") from error
