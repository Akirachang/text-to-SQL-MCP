#!/usr/bin/env python3
"""Print database schema to console."""

import asyncio
import sys

from text_to_sql_mcp.core.database import get_db
from text_to_sql_mcp.tools.schema import get_schema


async def main():
    """Print the database schema."""

    print("Fetching database schema...")
    print()

    try:
        db = get_db()
        await db.connect()

        schema = await get_schema()
        print(schema)
        print()
        print("Schema fetch SUCCESSFUL ✓")
        return 0

    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback

        traceback.print_exc()
        return 1
    finally:
        await db.disconnect()


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
