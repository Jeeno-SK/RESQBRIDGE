from django.db import migrations


def protect(apps, editor):
    if editor.connection.vendor != "postgresql":
        return
    role = editor.quote_name(editor.connection.settings_dict["NAME"] + "_runtime")
    for table in ("reports", "report_addenda", "attachments", "report_receipts"):
        editor.execute(f"REVOKE UPDATE, DELETE, TRUNCATE ON {table} FROM {role}")
    editor.execute(f"GRANT UPDATE (revoked_at, version) ON report_receipts TO {role}")
    editor.execute(
        "ALTER TABLE reports ADD CONSTRAINT report_point_bounds CHECK "
        "(point IS NULL OR (NOT ST_IsEmpty(point::geometry) AND "
        "ST_X(point::geometry) BETWEEN -180 AND 180 AND ST_Y(point::geometry) BETWEEN -90 AND 90))"
    )
    editor.execute("CREATE INDEX report_geography ON reports USING gist(point)")


def restore(apps, editor):
    if editor.connection.vendor != "postgresql":
        return
    role = editor.quote_name(editor.connection.settings_dict["NAME"] + "_runtime")
    editor.execute(
        f"REVOKE UPDATE (revoked_at, version) ON report_receipts FROM {role}"
    )
    for table in ("reports", "report_addenda", "attachments", "report_receipts"):
        editor.execute(f"GRANT UPDATE ON {table} TO {role}")
    editor.execute("DROP INDEX report_geography")
    editor.execute("ALTER TABLE reports DROP CONSTRAINT report_point_bounds")


class Migration(migrations.Migration):
    dependencies = [("witness_reporting", "0001_initial")]
    operations = [migrations.RunPython(protect, restore)]
