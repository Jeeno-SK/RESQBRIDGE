from django.db import migrations


def protect(apps, editor):
    if editor.connection.vendor == "postgresql":
        role = editor.quote_name(editor.connection.settings_dict["NAME"] + "_runtime")
        editor.execute(
            f"REVOKE UPDATE, DELETE, TRUNCATE ON dispatch_decisions FROM {role}"
        )


def reverse(apps, editor):
    if editor.connection.vendor == "postgresql":
        role = editor.quote_name(editor.connection.settings_dict["NAME"] + "_runtime")
        editor.execute(f"GRANT UPDATE ON dispatch_decisions TO {role}")


class Migration(migrations.Migration):
    dependencies = [("dispatch_center", "0001_initial")]
    operations = [migrations.RunPython(protect, reverse)]
