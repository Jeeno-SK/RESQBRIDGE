from django.conf import settings
from django.db.backends.postgresql.base import DatabaseWrapper as PostgreSQLWrapper

from common.simulation import verify_database_identity


class DatabaseWrapper(PostgreSQLWrapper):
    """Check the actual connection before handing it to migrations or requests."""

    def get_new_connection(self, conn_params):
        connection = super().get_new_connection(conn_params)
        try:
            connection.autocommit = True
            with connection.cursor() as cursor:
                verify_database_identity(cursor, settings.DB_IDENTITY)
        except Exception:
            connection.close()
            raise
        return connection
