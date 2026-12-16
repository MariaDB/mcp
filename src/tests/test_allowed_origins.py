"""Regression tests for comma-separated CORS origins."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from starlette.middleware.cors import CORSMiddleware


class TestAllowedOrigins(unittest.TestCase):
    def load_origins(self, value):
        with tempfile.TemporaryDirectory() as tmp:
            env = os.environ.copy()
            env["PYTHON_DOTENV_DISABLED"] = "1"
            env["LOG_FILE"] = str(Path(tmp) / "test.log")
            env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1])
            if value is None:
                env.pop("ALLOWED_ORIGINS", None)
            else:
                env["ALLOWED_ORIGINS"] = value
            result = subprocess.run(
                [sys.executable, "-c",
                 "import config, json; print(json.dumps(config.ALLOWED_ORIGINS))"],
                cwd=tmp, env=env, capture_output=True, text=True, check=True,
            )
            return json.loads(result.stdout)

    def test_spaces_and_empty_entries(self):
        origins = self.load_origins(" https://one.example,  https://two.example , ,")
        self.assertEqual(origins, ["https://one.example", "https://two.example"])
        middleware = CORSMiddleware(lambda *args: None, allow_origins=origins)
        self.assertTrue(middleware.is_allowed_origin("https://one.example"))
        self.assertTrue(middleware.is_allowed_origin("https://two.example"))
        self.assertFalse(middleware.is_allowed_origin("https://other.example"))

    def test_unset_preserves_defaults(self):
        self.assertIn("http://localhost", self.load_origins(None))

    def test_blank_list_does_not_allow_origins(self):
        self.assertEqual(self.load_origins(" , , "), [])


if __name__ == "__main__":
    unittest.main()
