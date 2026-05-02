"""Tests for the Embedding module."""

import numpy as np
import pytest

from src.embedding import EmbeddingResult, EmbeddingService


@pytest.fixture(scope="module")
def embedding_service():
    """Shared embedding service (model loads once for all tests)."""
    return EmbeddingService()


class TestEmbeddingService:
    """Unit tests for EmbeddingService."""

    def test_default_model_name(self, embedding_service):
        assert embedding_service.model_name == "all-MiniLM-L6-v2"

    def test_dimension_is_positive(self, embedding_service):
        assert embedding_service.dimension == 384

    def test_embed_text_returns_result(self, embedding_service):
        result = embedding_service.embed_text("hello world")
        assert isinstance(result, EmbeddingResult)
        assert result.text == "hello world"
        assert result.vector.shape == (384,)

    def test_embed_text_vector_is_normalized(self, embedding_service):
        result = embedding_service.embed_text("test normalization")
        norm = np.linalg.norm(result.vector)
        assert abs(norm - 1.0) < 1e-5, f"Expected unit norm, got {norm}"

    def test_embed_texts_batch(self, embedding_service):
        texts = ["first", "second", "third"]
        results = embedding_service.embed_texts(texts)
        assert len(results) == 3
        for i, res in enumerate(results):
            assert res.text == texts[i]
            assert res.vector.shape == (384,)

    def test_similar_texts_have_high_similarity(self, embedding_service):
        r1 = embedding_service.embed_text("The server handles load balancing")
        r2 = embedding_service.embed_text("Load balancing on the server")
        similarity = float(np.dot(r1.vector, r2.vector))
        assert similarity > 0.7, f"Expected high similarity, got {similarity}"

    def test_dissimilar_texts_have_low_similarity(self, embedding_service):
        r1 = embedding_service.embed_text("Kubernetes pod autoscaling")
        r2 = embedding_service.embed_text("Chocolate cake recipe ingredients")
        similarity = float(np.dot(r1.vector, r2.vector))
        assert similarity < 0.5, f"Expected low similarity, got {similarity}"
