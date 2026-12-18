import os

from django.core.management import BaseCommand, CommandError, call_command


class Command(BaseCommand):
    help = "Apply M00 through M04 in dependency order."

    def handle(self, *args, **options):
        if os.environ.get("RESQ_DB_PURPOSE") != "migration":
            raise CommandError("M04 bootstrap requires the migration role.")
        call_command("bootstrap_m03")
        call_command("migrate", "location_resolution", interactive=False)
