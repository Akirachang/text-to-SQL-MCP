#!/usr/bin/env python3
"""Test database connection."""

import asyncio
import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from text_to_sql_mcp.core.database import get_db
from text_to_sql_mcp.core.settings import get_settings


async def main():
    """Test the database connection."""

    print("Testing database connection...")
    print()

    try:
        settings = get_settings()
        print(f"Configuration: {settings}")
        print()

        db = get_db()
        await db.connect()
        print("✓ Connection established")

        if await db.test_connection():
            print("✓ Connection test successful")

            version = await db.execute_scalar("SELECT version()")
            print(f"✓ PostgreSQL version: {version}")

            db_count = await db.execute_scalar(
                """
                SELECT count(*)
                FROM information_schema.schemata
                WHERE schema_name NOT IN ('pg_catalog', 'information_schema')
                """
            )
            print(f"✓ User schemas found: {db_count}")

            print()
            print("Connection test PASSED ✓")
            return 0
        else:
            print("✗ Connection test failed")
            return 1

    except Exception as e:
        print(f"✗ Error: {e}")
        return 1
    finally:
        await db.disconnect()


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
