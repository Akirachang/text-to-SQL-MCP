"""MCP server entry point for text-to-sql."""

import asyncio
import logging
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from text_to_sql_mcp.core.database import get_db
from text_to_sql_mcp.core.security import QueryValidationError
from text_to_sql_mcp.tools.query import execute_query
from text_to_sql_mcp.tools.schema import get_sample_data, get_schema

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create MCP server instance
app = Server("text-to-sql-mcp")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available MCP tools."""

    return [
        Tool(
            name="get_schema",
            description="""Returns all tables, columns, data types, primary keys, and
            foreign key relationships from the database""",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": [],
            },
        ),
        Tool(
            name="get_sample_data",
            description="""Returns sample rows from a specified table to help understand
            the data structure and content""",
            inputSchema={
                "type": "object",
                "properties": {
                    "table_name": {
                        "type": "string",
                        "description": """Name of the table to get sample data from
                        (format: 'schema.table' or just 'table' for public schema)""",
                    },
                    "limit": {
                        "type": "number",
                        "description": """Maximum number of rows to return
                        (default: 5, max: configured MAX_ROWS)""",
                        "default": 5,
                    },
                },
                "required": ["table_name"],
            },
        ),
        Tool(
            name="execute_query",
            description="""Executes a SQL query and returns the results. Read-only
            queries only (SELECT statements). Results are limited to MAX_ROWS.""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sql": {
                        "type": "string",
                        "description": """The SQL query to execute
                        (must be a SELECT statement in read-only mode)""",
                    },
                },
                "required": ["sql"],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool execution requests."""

    try:
        if name == "get_schema":
            result = await get_schema()
            return [TextContent(type="text", text=result)]

        elif name == "get_sample_data":
            table_name = arguments.get("table_name")
            limit = arguments.get("limit", 5)

            if not table_name:
                raise ValueError("table_name is required")

            result = await get_sample_data(table_name, limit)
            return [TextContent(type="text", text=result)]

        elif name == "execute_query":
            sql = arguments.get("sql")

            if not sql:
                raise ValueError("sql is required")

            result = await execute_query(sql)
            return [TextContent(type="text", text=result)]

        else:
            raise ValueError(f"Unknown tool: {name}")

    except QueryValidationError as e:
        error_msg = f"Query validation failed: {str(e)}"
        logger.error(error_msg)
        return [TextContent(type="text", text=error_msg)]

    except ValueError as e:
        error_msg = f"Invalid arguments: {str(e)}"
        logger.error(error_msg)
        return [TextContent(type="text", text=error_msg)]

    except Exception as e:
        error_msg = f"Error executing {name}: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return [TextContent(type="text", text=error_msg)]


async def main():
    """Main entry point for the MCP server."""

    logger.info("Starting text-to-sql MCP server...")

    # Initialize database connection
    db = get_db()
    try:
        await db.connect()
        logger.info("Database connection established")

        # Test the connection
        if await db.test_connection():
            logger.info("Database connection test successful")
        else:
            logger.error("Database connection test failed")
            return

    except Exception as e:
        logger.error(f"Failed to connect to database: {e}")
        return

    # Run the MCP server
    try:
        async with stdio_server() as (read_stream, write_stream):
            logger.info("MCP server running on stdio")
            await app.run(
                read_stream, write_stream, app.create_initialization_options()
            )
    finally:
        await db.disconnect()
        logger.info("Database connection closed")


def run():
    """Entry point for the application."""

    asyncio.run(main())


if __name__ == "__main__":
    run()
