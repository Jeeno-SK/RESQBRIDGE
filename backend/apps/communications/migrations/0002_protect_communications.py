from django.db import migrations

TABLES = ("messages", "delivery_attempts", "message_acknowledgements")


def protect(apps, editor):
    if editor.connection.vendor != "postgresql":
        return
    role = editor.quote_name(editor.connection.settings_dict["NAME"] + "_runtime")
    for table in TABLES:
        editor.execute(f"REVOKE UPDATE, DELETE, TRUNCATE ON {table} FROM {role}")
    editor.execute(f"GRANT UPDATE (state, version) ON messages TO {role}")


def reverse(apps, editor):
    if editor.connection.vendor != "postgresql":
        return
    role = editor.quote_name(editor.connection.settings_dict["NAME"] + "_runtime")
    editor.execute(f"REVOKE UPDATE (state, version) ON messages FROM {role}")
    for table in TABLES:
        editor.execute(f"GRANT UPDATE ON {table} TO {role}")


class Migration(migrations.Migration):
    dependencies = [("communications", "0001_initial")]
    operations = [migrations.RunPython(protect, reverse)]
