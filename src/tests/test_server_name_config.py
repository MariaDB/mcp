import importlib
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


class TestServerNameConfig(unittest.TestCase):
    def _reload_modules(self):
        import config
        import server

        importlib.reload(config)
        importlib.reload(server)
        return config, server

    def tearDown(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("MCP_SERVER_NAME", None)
            self._reload_modules()

    def test_default_server_name_when_env_unset(self):
        env = os.environ.copy()
        env.pop("MCP_SERVER_NAME", None)
        with patch.dict(os.environ, env, clear=True):
            config, server = self._reload_modules()
            self.assertEqual(config.MCP_SERVER_NAME, "MariaDB_Server")
            instance = server.MariaDBServer()
            self.assertEqual(instance.mcp.name, "MariaDB_Server")

    def test_custom_server_name_from_env(self):
        with patch.dict(os.environ, {"MCP_SERVER_NAME": "MariaDB_Prod"}):
            config, server = self._reload_modules()
            self.assertEqual(config.MCP_SERVER_NAME, "MariaDB_Prod")
            instance = server.MariaDBServer()
            self.assertEqual(instance.mcp.name, "MariaDB_Prod")

    def test_whitespace_only_env_falls_back_to_default(self):
        with patch.dict(os.environ, {"MCP_SERVER_NAME": "   "}):
            config, server = self._reload_modules()
            self.assertEqual(config.MCP_SERVER_NAME, "MariaDB_Server")
            instance = server.MariaDBServer()
            self.assertEqual(instance.mcp.name, "MariaDB_Server")

    def test_explicit_constructor_argument_overrides_env(self):
        with patch.dict(os.environ, {"MCP_SERVER_NAME": "MariaDB_Staging"}):
            _, server = self._reload_modules()
            instance = server.MariaDBServer(server_name="Explicit_Name")
            self.assertEqual(instance.mcp.name, "Explicit_Name")


if __name__ == "__main__":
    unittest.main()
