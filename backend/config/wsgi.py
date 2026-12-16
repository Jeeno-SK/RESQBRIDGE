import os

from django.core.wsgi import get_wsgi_application

from common.simulation import UnsafeEnvironment

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
if os.environ.get("RESQ_DB_PURPOSE") != "runtime":
    raise UnsafeEnvironment("HTTP service requires the runtime database role.")
application = get_wsgi_application()

from common.health import read_health  # noqa: E402

if not read_health():
    raise UnsafeEnvironment("Database identity or PostGIS preflight failed.")
