"""Idempotently create missing Geolocation model tables and columns without dropping data."""
from django.apps import apps
from django.db import connection


def ensure_core_schema():
    """Bring the physical core schema in line with the current Django models."""
    if connection.vendor != "postgresql":
        return

    with connection.schema_editor() as schema_editor:
        existing_tables = set(connection.introspection.table_names())
        for model in apps.get_app_config("core").get_models():
            table_name = model._meta.db_table
            if table_name not in existing_tables:
                schema_editor.create_model(model)
                existing_tables.add(table_name)
                continue

            with connection.cursor() as cursor:
                description = connection.introspection.get_table_description(cursor, table_name)
            existing_columns = {column.name for column in description}
            for field in model._meta.local_concrete_fields:
                if field.column not in existing_columns:
                    schema_editor.add_field(model, field)
                    existing_columns.add(field.column)
