import os

from django.core.management import BaseCommand, CommandError, call_command


class Command(BaseCommand):
    help = "Apply the accepted M00–M02 migrations followed by M03."

    def handle(self, *args, **options):
        if os.environ.get("RESQ_DB_PURPOSE") != "migration":
            raise CommandError("M03 bootstrap requires the migration role.")
        call_command("bootstrap_m02")
        call_command("migrate", "witness_reporting", interactive=False)
