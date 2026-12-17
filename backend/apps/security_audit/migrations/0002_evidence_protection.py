from django.db import migrations


def protect(apps, editor):
    if editor.connection.vendor != "postgresql":
        return
    role = editor.quote_name(editor.connection.settings_dict["NAME"] + "_runtime")
    for name in ("audit_events", "security_events"):
        editor.execute(
            f"ALTER TABLE {name} ADD CONSTRAINT {name}_metadata_object "
            "CHECK (jsonb_typeof(metadata) = 'object')"
        )
        editor.execute(f"REVOKE UPDATE, DELETE, TRUNCATE ON {name} FROM {role}")


def restore(apps, editor):
    if editor.connection.vendor != "postgresql":
        return
    role = editor.quote_name(editor.connection.settings_dict["NAME"] + "_runtime")
    for name in ("audit_events", "security_events"):
        editor.execute(f"ALTER TABLE {name} DROP CONSTRAINT {name}_metadata_object")
        editor.execute(f"GRANT UPDATE ON {name} TO {role}")


class Migration(migrations.Migration):
    dependencies = [("security_audit", "0001_initial")]
    operations = [migrations.RunPython(protect, restore)]
