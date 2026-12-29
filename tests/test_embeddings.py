import runpy
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


class EmbeddingErrorTests(unittest.IsolatedAsyncioTestCase):
    async def test_huggingface_error_without_google_api_core(self):
        modules = {
            "config": Mock(HF_MODEL="test-model"),
            "openai": Mock(OpenAIError=type("OpenAIError", (Exception,), {})),
            "google.api_core": None,
            "google.genai": None,
        }
        with patch.dict(sys.modules, modules):
            namespace = runpy.run_path(str(Path(__file__).parents[1] / "src" / "embeddings.py"))

        service_class = namespace["EmbeddingService"]
        service = service_class.__new__(service_class)
        service.provider = "huggingface"
        service.default_model = "test-model"
        service.huggingface_client = Mock()
        error = ValueError("model encoding failed")
        service.huggingface_client.encode.side_effect = error

        with self.assertRaisesRegex(RuntimeError, "Embedding generation failed: model encoding failed") as caught:
            await service.embed("hello")
        self.assertIs(caught.exception.__cause__, error)
