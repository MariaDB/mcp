import asyncio
import unittest
from unittest.mock import Mock, patch

import embeddings


class TestEmbeddingErrors(unittest.TestCase):
    def test_missing_gemini_sdk_preserves_other_provider_errors(self):
        service = embeddings.EmbeddingService.__new__(embeddings.EmbeddingService)
        service.provider = "huggingface"
        service.default_model = "BAAI/bge-m3"
        service.huggingface_client = Mock()
        service.huggingface_client.encode.side_effect = ValueError("encoding failed")

        with patch.object(embeddings, "GeminiAPIError", embeddings._UnavailableProviderError):
            with self.assertRaisesRegex(RuntimeError, "encoding failed") as error:
                asyncio.run(service.embed("hello"))
        self.assertIsInstance(error.exception.__cause__ or error.exception.__context__, ValueError)

    def test_missing_openai_sdk_does_not_classify_other_errors_as_openai(self):
        service = embeddings.EmbeddingService.__new__(embeddings.EmbeddingService)
        service.provider = "huggingface"
        service.default_model = "BAAI/bge-m3"
        service.huggingface_client = Mock()
        service.huggingface_client.encode.side_effect = ValueError("encoding failed")

        with patch.object(embeddings, "OpenAIError", embeddings._UnavailableProviderError):
            with self.assertRaisesRegex(RuntimeError, "Embedding generation failed: encoding failed"):
                asyncio.run(service.embed("hello"))
