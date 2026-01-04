"""Query execution tool."""

import json

from text_to_sql_mcp.core.database import get_db
from text_to_sql_mcp.core.security import QueryValidationError, get_validator
from text_to_sql_mcp.core.settings import get_settings


async def execute_query(sql: str) -> str:
    """
    Execute a SQL query and return results.
    """
    db = get_db()
    settings = get_settings()
    validator = get_validator()

    # Validate the query
    validator.validate_or_raise(sql)

    try:
        # Execute the query
        rows = await db.execute_query(sql)

        # Limit the number of rows returned
        if len(rows) > settings.max_rows:
            rows = rows[: settings.max_rows]
            result = {
                "rows": rows,
                "row_count": len(rows),
                "truncated": True,
                "message": f"Results limited to {settings.max_rows} rows",
            }
        else:
            result = {
                "rows": rows,
                "row_count": len(rows),
                "truncated": False,
            }

        return json.dumps(result, indent=2, default=str)

    except QueryValidationError:
        raise
    except Exception as e:
        error_result = {
            "error": str(e),
            "query": sql,
        }
        raise Exception(json.dumps(error_result, indent=2))
