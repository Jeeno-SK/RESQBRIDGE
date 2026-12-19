import os

from django.core.management import BaseCommand, CommandError, call_command


class Command(BaseCommand):
    help = "Apply the accepted MVP migrations through M13."

    def handle(self, *args, **options):
        if os.environ.get("RESQ_DB_PURPOSE") != "migration":
            raise CommandError("M13 bootstrap requires the migration role.")
        call_command("bootstrap_m16")
        call_command("migrate", "resource_coordination", interactive=False)
