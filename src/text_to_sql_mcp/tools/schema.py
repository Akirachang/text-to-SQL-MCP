"""Schema inspection tools."""

import json

from ..core.database import get_db
from ..core.settings import get_settings


async def get_schema() -> str:
    """Get the complete database schema including tables, columns, types, and foreign keys."""
    db = get_db()

    # Query to get all tables, columns, and their types
    tables_query = """
    SELECT
        c.table_schema,
        c.table_name,
        c.column_name,
        c.data_type,
        c.is_nullable,
        c.column_default,
        c.ordinal_position
    FROM
        information_schema.columns c
    JOIN
        information_schema.tables t
        ON c.table_schema = t.table_schema
        AND c.table_name = t.table_name
    WHERE
        t.table_type = 'BASE TABLE'
        AND c.table_schema NOT IN ('pg_catalog', 'information_schema')
    ORDER BY
        c.table_schema, c.table_name, c.ordinal_position
    """

    # Query to get foreign key relationships
    foreign_key_query = """
    SELECT
        tc.table_schema,
        tc.table_name,
        kcu.column_name,
        ccu.table_schema AS foreign_table_schema,
        ccu.table_name AS foreign_table_name,
        ccu.column_name AS foreign_column_name,
        tc.constraint_name
    FROM
        information_schema.table_constraints AS tc
        JOIN information_schema.key_column_usage AS kcu
          ON tc.constraint_name = kcu.constraint_name
          AND tc.table_schema = kcu.table_schema
        JOIN information_schema.constraint_column_usage AS ccu
          ON ccu.constraint_name = tc.constraint_name
          AND ccu.table_schema = tc.table_schema
    WHERE
        tc.constraint_type = 'FOREIGN KEY'
        AND tc.table_schema NOT IN ('pg_catalog', 'information_schema')
    ORDER BY
        tc.table_schema, tc.table_name, kcu.column_name
    """

    # Get primary key information
    primary_key_query = """
    SELECT
        tc.table_schema,
        tc.table_name,
        kcu.column_name,
        tc.constraint_name
    FROM
        information_schema.table_constraints AS tc
        JOIN information_schema.key_column_usage AS kcu
          ON tc.constraint_name = kcu.constraint_name
          AND tc.table_schema = kcu.table_schema
    WHERE
        tc.constraint_type = 'PRIMARY KEY'
        AND tc.table_schema NOT IN ('pg_catalog', 'information_schema')
    ORDER BY
        tc.table_schema, tc.table_name, kcu.ordinal_position
    """

    # Execute queries
    columns = await db.execute_query(tables_query)
    foreign_keys = await db.execute_query(foreign_key_query)
    primary_keys = await db.execute_query(primary_key_query)

    # Organize data by schema and table
    schema_data = {}

    for col in columns:
        schema_name = col["table_schema"]
        table_name = col["table_name"]

        if schema_name not in schema_data:
            schema_data[schema_name] = {}

        if table_name not in schema_data[schema_name]:
            schema_data[schema_name][table_name] = {
                "columns": [],
                "primary_keys": [],
                "foreign_keys": [],
            }

        schema_data[schema_name][table_name]["columns"].append(
            {
                "name": col["column_name"],
                "type": col["data_type"],
                "nullable": col["is_nullable"] == "YES",
                "default": col["column_default"],
                "position": col["ordinal_position"],
            }
        )

    # Add primary keys
    for primary_key in primary_keys:
        schema_name = primary_key["table_schema"]
        table_name = primary_key["table_name"]
        if schema_name in schema_data and table_name in schema_data[schema_name]:
            schema_data[schema_name][table_name]["primary_keys"].append(
                primary_key["column_name"]
            )

    # Add foreign keys
    for foreign_key in foreign_keys:
        schema_name = foreign_key["table_schema"]
        table_name = foreign_key["table_name"]
        if schema_name in schema_data and table_name in schema_data[schema_name]:
            schema_data[schema_name][table_name]["foreign_keys"].append(
                {
                    "column": foreign_key["column_name"],
                    "references_table": foreign_key["foreign_table_name"],
                    "references_column": foreign_key["foreign_column_name"],
                    "references_schema": foreign_key["foreign_table_schema"],
                    "constraint_name": foreign_key["constraint_name"],
                }
            )

    return json.dumps(schema_data, indent=2)


async def get_sample_data(table_name: str, limit: int = 5) -> str:
    """Get sample rows from a specified table."""

    db = get_db()
    settings = get_settings()

    # Ensure limit doesn't exceed max_rows
    limit = min(limit, settings.max_rows)

    # Validate table name format (basic check)
    if not table_name or ".." in table_name:
        raise ValueError("Invalid table name")

    # Split schema and table if provided
    parts = table_name.split(".")
    if len(parts) == 2:
        schema, table = parts
    elif len(parts) == 1:
        schema = "public"
        table = parts[0]
    else:
        raise ValueError("Invalid table name format")

    # Verify table exists
    check_query = """
    SELECT EXISTS (
        SELECT 1
        FROM information_schema.tables
        WHERE table_schema = $1
        AND table_name = $2
    )
    """
    exists = await db.execute_scalar(check_query, schema, table)

    if not exists:
        raise ValueError(f"Table {schema}.{table} does not exist")

    query = f'SELECT * FROM "{schema}"."{table}" LIMIT $1'
    rows = await db.execute_query(query, limit)

    return json.dumps(rows, indent=2, default=str)
