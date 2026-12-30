import os
import sys
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from server import MariaDBServer


class TestStartupResilience(unittest.IsolatedAsyncioTestCase):
    async def test_run_async_server_starts_when_initial_pool_fails(self):
        srv = MariaDBServer()
        srv.initialize_pool = AsyncMock(side_effect=ConnectionError("DB unreachable at startup"))
        srv.mcp.run_async = AsyncMock()
        srv.close_pool = AsyncMock()

        await srv.run_async_server(transport="stdio")

        srv.initialize_pool.assert_awaited_once()
        srv.mcp.run_async.assert_awaited_once_with(transport="stdio")

    def test_register_tools_succeeds_without_initialized_pool(self):
        srv = MariaDBServer()
        self.assertIsNone(srv.pool)
        srv.register_tools()

    async def test_execute_query_lazily_initializes_pool_when_db_recovers(self):
        srv = MariaDBServer()
        self.assertIsNone(srv.pool)

        mock_cursor = AsyncMock()
        mock_cursor.description = [("val",)]
        mock_cursor.fetchone = AsyncMock(return_value={"DATABASE()": "testdb"})
        mock_cursor.fetchall = AsyncMock(return_value=[{"val": 1}])
        mock_cursor.__aenter__ = AsyncMock(return_value=mock_cursor)
        mock_cursor.__aexit__ = AsyncMock(return_value=False)

        mock_conn = MagicMock()
        mock_conn.cursor = MagicMock(return_value=mock_cursor)
        mock_conn.__aenter__ = AsyncMock(return_value=mock_conn)
        mock_conn.__aexit__ = AsyncMock(return_value=False)

        mock_pool = MagicMock()
        mock_pool.acquire = MagicMock(return_value=mock_conn)

        async def fake_init_pool():
            srv.pool = mock_pool

        srv.initialize_pool = AsyncMock(side_effect=fake_init_pool)

        rows = await srv._execute_query("SELECT 1 AS val")
        srv.initialize_pool.assert_awaited_once()
        self.assertEqual(rows, [{"val": 1}])

    async def test_execute_query_raises_runtime_error_when_lazy_init_fails(self):
        srv = MariaDBServer()
        srv.initialize_pool = AsyncMock(side_effect=ConnectionError("Still unreachable"))

        with self.assertRaises(RuntimeError) as ctx:
            await srv._execute_query("SELECT 1")
        self.assertIn("Database connection pool not available", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
