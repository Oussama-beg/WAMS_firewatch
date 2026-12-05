"""Idempotent schema compatibility repair for the Report service.

Some existing deployments recorded ``core.0001_initial`` before the current
Report vote models were added. This repair creates missing tables
and adds missing columns without deleting existing reports or comments.
"""

from django.apps import apps
from django.db import connection


def ensure_core_schema():
    """Bring the physical core schema up to the current Django model shape."""
    if connection.vendor != "postgresql":
        return

    with connection.schema_editor() as schema_editor:
        existing_tables = set(connection.introspection.table_names())

        # Models are declared in dependency order: Report before Comment,
        # ReportVote and the other models that reference it.
        for model in apps.get_app_config("core").get_models():
            table_name = model._meta.db_table

            if table_name not in existing_tables:
                schema_editor.create_model(model)
                existing_tables.add(table_name)
                continue

            with connection.cursor() as cursor:
                description = connection.introspection.get_table_description(
                    cursor, table_name
                )
            existing_columns = {column.name for column in description}

            for field in model._meta.local_concrete_fields:
                if field.column in existing_columns:
                    continue

                schema_editor.add_field(model, field)
                existing_columns.add(field.column)
