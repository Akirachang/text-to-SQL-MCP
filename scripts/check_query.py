#!/usr/bin/env python3
"""Run a test query."""

import asyncio
import sys

from text_to_sql_mcp.core.database import get_db
from text_to_sql_mcp.tools.query import execute_query


async def main():
    """Run a test query."""

    test_query = sys.argv[1] if len(sys.argv) > 1 else "SELECT 1 as test"

    print(f"Executing query: {test_query}")
    print()

    try:
        db = get_db()
        await db.connect()

        result = await execute_query(test_query)
        print("Query result:")
        print(result)
        print()
        print("Query execution SUCCESSFUL ✓")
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
