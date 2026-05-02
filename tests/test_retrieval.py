"""Tests for the Retrieval module."""

import pytest

from src.embedding import EmbeddingService
from src.retrieval import RetrievalResult, RetrievalService, RetrievalStrategy
from src.storage import VectorStore

SAMPLE_TEXTS = [
    "Load balancing distributes traffic across multiple servers.",
    "Encryption protects data at rest and in transit using TLS.",
    "The CI/CD pipeline automates testing and deployment.",
]


@pytest.fixture(scope="module")
def retrieval_service():
    """Build a retrieval service with sample data."""
    emb = EmbeddingService()
    store = VectorStore(dimension=emb.dimension)

    for text in SAMPLE_TEXTS:
        result = emb.embed_text(text)
        store.add(text, result.vector)

    return RetrievalService(embedding_service=emb, vector_store=store)


class TestRetrievalService:
    """Unit tests for RetrievalService."""

    def test_raw_search_returns_result(self, retrieval_service):
        result = retrieval_service.search_raw("server traffic", top_k=2)
        assert isinstance(result, RetrievalResult)
        assert result.strategy == RetrievalStrategy.RAW
        assert result.expanded_query is None
        assert len(result.results) == 2

    def test_raw_search_finds_relevant_chunk(self, retrieval_service):
        result = retrieval_service.search_raw("load balancing servers", top_k=1)
        assert "Load balancing" in result.results[0].text

    def test_enhanced_search_returns_result(self, retrieval_service):
        result = retrieval_service.search_enhanced(
            "security", expanded_query="encryption TLS data protection", top_k=2
        )
        assert isinstance(result, RetrievalResult)
        assert result.strategy == RetrievalStrategy.AI_ENHANCED
        assert result.expanded_query == "encryption TLS data protection"

    def test_enhanced_search_finds_relevant_chunk(self, retrieval_service):
        result = retrieval_service.search_enhanced(
            "security",
            expanded_query="encryption TLS data protection certificates",
            top_k=1,
        )
        assert "Encryption" in result.results[0].text

    def test_raw_vs_enhanced_may_differ(self, retrieval_service):
        """Strategy B with a better query may surface different results."""
        raw = retrieval_service.search_raw("deployment process", top_k=3)
        enhanced = retrieval_service.search_enhanced(
            "deployment process",
            expanded_query="CI/CD pipeline automated testing deployment continuous integration",
            top_k=3,
        )
        # At minimum, both return results
        assert len(raw.results) > 0
        assert len(enhanced.results) > 0
