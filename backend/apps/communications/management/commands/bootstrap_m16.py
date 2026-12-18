import os

from django.core.management import BaseCommand, CommandError, call_command


class Command(BaseCommand):
    help = "Apply the accepted MVP migrations and M16 communication tables."

    def handle(self, *args, **options):
        if os.environ.get("RESQ_DB_PURPOSE") != "migration":
            raise CommandError("M16 bootstrap requires the migration role.")
        call_command("bootstrap_m12")
        call_command("migrate", "communications", interactive=False)
