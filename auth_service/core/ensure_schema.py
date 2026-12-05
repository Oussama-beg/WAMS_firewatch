"""Code map: Authentication service: account registration, login, profiles, roles, and Django Admin. File: ensure_schema.py."""
"""Idempotent repairs for databases created by earlier FireWatch releases.

The old project generated migrations inside containers instead of shipping them.
Django can therefore see an old ``0001_initial`` as applied even when that
migration file was regenerated with newer models. This module compares the
physical PostgreSQL schema with the current Django models and adds only missing
tables/columns. It never drops tables, columns, rows, or database volumes.
"""

from django.apps import apps
from django.db import connection


# Function ensure_core_schema: Create missing Django model tables and add missing columns without dropping data.
def ensure_core_schema():
    """Create missing core tables and add missing model columns safely."""
    if connection.vendor != "postgresql":
        return

    # SchemaEditor uses Django's model metadata to create correct column types,
    # foreign keys, indexes, and defaults instead of hard-coding SQL types.
    with connection.schema_editor() as schema_editor:
        existing_tables = set(connection.introspection.table_names())

        # Model order matters: referenced tables (for example Report) must
        # exist before tables with foreign keys (for example Comment).
        for model in apps.get_app_config("core").get_models():
            table_name = model._meta.db_table

            if table_name not in existing_tables:
                schema_editor.create_model(model)
                existing_tables.add(table_name)
                continue

            # Inspect this table again after every change so that the check
            # remains correct if multiple fields are added in one startup.
            with connection.cursor() as cursor:
                description = connection.introspection.get_table_description(
                    cursor, table_name
                )
            existing_columns = {column.name for column in description}

            for field in model._meta.local_concrete_fields:
                if field.column in existing_columns:
                    continue

                # Add only missing columns. Existing values and columns are
                # left untouched; Django applies model defaults where needed.
                schema_editor.add_field(model, field)
                existing_columns.add(field.column)

    # Normalize the legacy "authority" value to the single officer role.
    # This is an in-place data update; no accounts or permissions are deleted.
    with connection.cursor() as cursor:
        cursor.execute("UPDATE core_user SET role = 'officer' WHERE role = 'authority'")


# Function ensure_profile_photo_column: Keep the legacy helper name while running the complete auth schema repair.
def ensure_profile_photo_column():
    """Backward-compatible wrapper retained for older startup commands."""
    ensure_core_schema()
