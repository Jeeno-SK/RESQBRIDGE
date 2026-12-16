from django.db import migrations


def require_object(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        schema_editor.execute(
            "ALTER TABLE outbox_events ADD CONSTRAINT outbox_payload_object "
            "CHECK (jsonb_typeof(payload) = 'object')"
        )


def drop_requirement(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        schema_editor.execute(
            "ALTER TABLE outbox_events DROP CONSTRAINT outbox_payload_object"
        )


class Migration(migrations.Migration):
    dependencies = [("outbox", "0001_initial")]
    operations = [migrations.RunPython(require_object, drop_requirement)]
