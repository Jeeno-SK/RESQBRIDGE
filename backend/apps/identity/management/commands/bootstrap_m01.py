import os

from django.core.management import BaseCommand, CommandError, call_command


class Command(BaseCommand):
    help = "Apply the M00 infrastructure and M01 identity migrations in order."

    def handle(self, *args, **options):
        if os.environ.get("RESQ_DB_PURPOSE") != "migration":
            raise CommandError("M01 bootstrap requires the migration role.")
        call_command("bootstrap_m00")
        call_command("migrate", "identity", interactive=False)
        call_command("migrate", "auth", interactive=False)
