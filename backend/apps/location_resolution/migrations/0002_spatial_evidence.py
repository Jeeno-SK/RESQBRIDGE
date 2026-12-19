from django.db import migrations

TABLES = ("location_observations", "location_resolutions")


def protect(apps, editor):
    if editor.connection.vendor != "postgresql":
        return
    runtime = editor.quote_name(editor.connection.settings_dict["NAME"] + "_runtime")
    for table in TABLES:
        editor.execute(f"REVOKE UPDATE, DELETE, TRUNCATE ON {table} FROM {runtime}")
        editor.execute(f"CREATE INDEX {table}_geography ON {table} USING gist(point)")
        editor.execute(
            f"ALTER TABLE {table} ADD CONSTRAINT {table}_bounds CHECK "
            "(point IS NULL OR (NOT ST_IsEmpty(point::geometry) AND "
            "ST_X(point::geometry) BETWEEN -180 AND 180 AND "
            "ST_Y(point::geometry) BETWEEN -90 AND 90))"
        )


def reverse(apps, editor):
    if editor.connection.vendor != "postgresql":
        return
    runtime = editor.quote_name(editor.connection.settings_dict["NAME"] + "_runtime")
    for table in TABLES:
        editor.execute(f"ALTER TABLE {table} DROP CONSTRAINT {table}_bounds")
        editor.execute(f"DROP INDEX {table}_geography")
        editor.execute(f"GRANT UPDATE ON {table} TO {runtime}")


class Migration(migrations.Migration):
    dependencies = [("location_resolution", "0001_initial")]
    operations = [migrations.RunPython(protect, reverse)]
