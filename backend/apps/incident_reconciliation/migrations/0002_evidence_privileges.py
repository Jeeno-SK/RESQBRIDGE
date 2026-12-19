from django.db import migrations

TABLES = {
    "incidents": "state, version, resolution_id",
    "incident_reports": "unlinked_at, unlinked_by_id, unlink_reason, version",
    "match_candidates": "state, reviewer_id, reviewed_at, version",
    "incident_events": "",
}


def protect(apps, editor):
    if editor.connection.vendor != "postgresql":
        return
    role = editor.quote_name(editor.connection.settings_dict["NAME"] + "_runtime")
    for table, mutable in TABLES.items():
        editor.execute(f"REVOKE UPDATE, DELETE, TRUNCATE ON {table} FROM {role}")
        if mutable:
            editor.execute(f"GRANT UPDATE ({mutable}) ON {table} TO {role}")


def reverse(apps, editor):
    if editor.connection.vendor != "postgresql":
        return
    role = editor.quote_name(editor.connection.settings_dict["NAME"] + "_runtime")
    for table, mutable in TABLES.items():
        if mutable:
            editor.execute(f"REVOKE UPDATE ({mutable}) ON {table} FROM {role}")
        editor.execute(f"GRANT UPDATE ON {table} TO {role}")


class Migration(migrations.Migration):
    dependencies = [("incident_reconciliation", "0001_initial")]
    operations = [migrations.RunPython(protect, reverse)]
