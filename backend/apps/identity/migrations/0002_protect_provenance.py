from django.db import migrations


def protect(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        name = schema_editor.connection.settings_dict["NAME"]
        role = schema_editor.quote_name(f"{name}_runtime")
        schema_editor.execute(
            f"REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON identity_platform_grants, "
            f"identity_enrollments FROM {role}"
        )
        schema_editor.execute(f"GRANT DELETE ON django_session TO {role}")


def restore(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        name = schema_editor.connection.settings_dict["NAME"]
        role = schema_editor.quote_name(f"{name}_runtime")
        schema_editor.execute(
            f"GRANT INSERT, UPDATE ON identity_platform_grants, identity_enrollments TO {role}"
        )
        schema_editor.execute(f"REVOKE DELETE ON django_session FROM {role}")


class Migration(migrations.Migration):
    dependencies = [("identity", "0001_initial"), ("sessions", "0001_initial")]
    operations = [migrations.RunPython(protect, restore)]
