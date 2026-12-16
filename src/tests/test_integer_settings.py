"""Tests for integer environment settings in config.py."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class TestIntegerSettings(unittest.TestCase):
    def run_config(self, overrides):
        with tempfile.TemporaryDirectory() as tmp:
            env = os.environ.copy()
            names = ("DB_PORT", "LOG_MAX_BYTES", "LOG_BACKUP_COUNT", "MCP_MAX_POOL_SIZE")
            for name in names:
                env.pop(name, None)
            env.update(overrides)
            env["PYTHON_DOTENV_DISABLED"] = "1"
            env["LOG_FILE"] = str(Path(tmp) / "test.log")
            env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1])
            env["DB_USER"] = "test"
            env["DB_PASSWORD"] = "test"
            env.pop("EMBEDDING_PROVIDER", None)
            return subprocess.run(
                [sys.executable, "-c",
                 "import config; print(config.DB_PORT, config.LOG_MAX_BYTES, "
                 "config.LOG_BACKUP_COUNT, config.MCP_MAX_POOL_SIZE)"],
                cwd=tmp, env=env, capture_output=True, text=True,
            )

    def test_defaults_and_valid_values(self):
        for overrides, expected in (
            ({}, "3306 10485760 5 10"),
            ({"DB_PORT": "3307", "LOG_MAX_BYTES": "2048",
              "LOG_BACKUP_COUNT": "2", "MCP_MAX_POOL_SIZE": "4"}, "3307 2048 2 4"),
        ):
            with self.subTest(overrides=overrides):
                result = self.run_config(overrides)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), expected)

    def test_invalid_values_name_the_setting(self):
        for name in ("DB_PORT", "LOG_MAX_BYTES", "LOG_BACKUP_COUNT", "MCP_MAX_POOL_SIZE"):
            for value in ("invalid", ""):
                with self.subTest(name=name, value=value):
                    result = self.run_config({name: value})
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(f"{name} must be an integer", result.stderr)


if __name__ == "__main__":
    unittest.main()
