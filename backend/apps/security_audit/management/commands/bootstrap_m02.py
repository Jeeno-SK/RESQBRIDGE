import os

from django.core.management import BaseCommand, CommandError, call_command


class Command(BaseCommand):
    help = "Apply the accepted M00/M01 migrations followed by M02."

    def handle(self, *args, **options):
        if os.environ.get("RESQ_DB_PURPOSE") != "migration":
            raise CommandError("M02 bootstrap requires the migration role.")
        call_command("bootstrap_m01")
        call_command("migrate", "security_audit", interactive=False)
