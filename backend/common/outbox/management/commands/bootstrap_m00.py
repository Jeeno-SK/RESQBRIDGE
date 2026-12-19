import os

from django.core.management import BaseCommand, CommandError, call_command
from django.db import connection
from psycopg import sql


class Command(BaseCommand):
    help = "Apply M00 infrastructure migrations in an isolated database."

    def handle(self, *args, **options):
        if os.environ.get("RESQ_DB_PURPOSE") != "migration":
            raise CommandError("M00 bootstrap requires the migration role.")
        call_command("migrate", "outbox", interactive=False)
        runtime_role = connection.settings_dict["NAME"] + "_runtime"
        with connection.cursor() as cursor:
            cursor.execute(
                sql.SQL("REVOKE INSERT, UPDATE ON django_migrations FROM {}").format(
                    sql.Identifier(runtime_role)
                )
            )
            cursor.execute(
                sql.SQL("REVOKE UPDATE ON consumer_receipts FROM {}").format(
                    sql.Identifier(runtime_role)
                )
            )
        self.stdout.write("M00 migration and runtime privilege checks complete.")
