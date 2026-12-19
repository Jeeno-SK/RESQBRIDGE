import os

from django.conf import settings
from django.core.management import BaseCommand, CommandError, call_command


class Command(BaseCommand):
    help = "Apply the accepted MVP and the optional M08 development migration."

    def handle(self, *args, **options):
        if os.environ.get("RESQ_DB_PURPOSE") != "migration":
            raise CommandError("Release bootstrap requires the migration role.")
        call_command("bootstrap_m13")
        if settings.OUTBOX_RELEASE_PROFILE == "m08":
            call_command("migrate", "hazard_intelligence", interactive=False)
