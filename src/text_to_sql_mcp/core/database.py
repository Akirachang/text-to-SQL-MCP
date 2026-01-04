"""Database connection management using asyncpg."""

from contextlib import asynccontextmanager
from typing import Any

import asyncpg

from .settings import get_settings


class DatabaseConnection:
    def __init__(self):
        self.pool: asyncpg.Pool | None = None
        self.settings = get_settings()

    async def connect(self) -> None:
        if self.pool is None:
            self.pool = await asyncpg.create_pool(
                self.settings.database_url,
                min_size=1,
                max_size=10,
                command_timeout=self.settings.query_timeout,
            )

    async def disconnect(self) -> None:
        if self.pool is not None:
            await self.pool.close()
            self.pool = None

    @asynccontextmanager
    async def acquire(self):
        if self.pool is None:
            await self.connect()

        async with self.pool.acquire() as connection:
            yield connection

    async def execute_query(
        self, query: str, *args, timeout: float | None = None
    ) -> list[dict[str, Any]]:
        async with self.acquire() as conn:
            timeout = timeout or self.settings.query_timeout
            rows = await conn.fetch(query, *args, timeout=timeout)
            return [dict(row) for row in rows]

    async def execute_scalar(
        self, query: str, *args, timeout: float | None = None
    ) -> Any:
        async with self.acquire() as conn:
            timeout = timeout or self.settings.query_timeout
            return await conn.fetchval(query, *args, timeout=timeout)

    async def test_connection(self) -> bool:
        try:
            result = await self.execute_scalar("SELECT 1")
            return result == 1
        except Exception:
            return False


# Global database connection instance
_db_connection: DatabaseConnection | None = None


def get_db() -> DatabaseConnection:
    global _db_connection
    if _db_connection is None:
        _db_connection = DatabaseConnection()
    return _db_connection
