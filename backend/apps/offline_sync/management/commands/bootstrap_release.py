import os

from django.conf import settings
from django.core.management import BaseCommand, CommandError, call_command


class Command(BaseCommand):
    help = "Apply the accepted MVP and any enabled development migrations."

    def handle(self, *args, **options):
        if os.environ.get("RESQ_DB_PURPOSE") != "migration":
            raise CommandError("Release bootstrap requires the migration role.")
        call_command("bootstrap_m13")
        modules = (
            ("m05", "offline_sync"),
            ("m08", "hazard_intelligence"),
            ("m09", "victim_management"),
            ("m10", "guidance"),
        )
        for profile, app in modules:
            if settings.OUTBOX_RELEASE_PROFILE in {profile, "stage3"}:
                call_command("migrate", app, interactive=False)
