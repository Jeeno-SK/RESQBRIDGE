from django.db import migrations

TABLES = ("resources", "assignments", "resource_status_events")


def protect(apps, editor):
    if editor.connection.vendor != "postgresql":
        return
    role = editor.quote_name(editor.connection.settings_dict["NAME"] + "_runtime")
    for table in TABLES:
        editor.execute(f"REVOKE UPDATE, DELETE, TRUNCATE ON {table} FROM {role}")
    editor.execute(f"GRANT UPDATE (state, version) ON resources TO {role}")
    editor.execute(
        f"GRANT UPDATE (state, version, accepted_at, accepted_by_id) ON assignments TO {role}"
    )


def reverse(apps, editor):
    if editor.connection.vendor != "postgresql":
        return
    role = editor.quote_name(editor.connection.settings_dict["NAME"] + "_runtime")
    editor.execute(f"REVOKE UPDATE (state, version) ON resources FROM {role}")
    editor.execute(
        f"REVOKE UPDATE (state, version, accepted_at, accepted_by_id) ON assignments FROM {role}"
    )
    for table in TABLES:
        editor.execute(f"GRANT UPDATE ON {table} TO {role}")


class Migration(migrations.Migration):
    dependencies = [("resource_coordination", "0001_initial")]
    operations = [migrations.RunPython(protect, reverse)]
