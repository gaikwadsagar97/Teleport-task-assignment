"""Tests for the end-to-end RAG Pipeline."""

import pytest

from src.pipeline import RAGPipeline
from src.query_expansion import MockQueryExpander
from src.retrieval import RetrievalStrategy


@pytest.fixture(scope="module")
def pipeline():
    """Pipeline with mock expander and default dataset."""
    p = RAGPipeline(query_expander=MockQueryExpander())
    p.ingest()
    return p


class TestRAGPipeline:
    """Integration tests for the full pipeline."""

    def test_ingest_loads_all_chunks(self, pipeline):
        assert pipeline.store_size == 10  # 10 paragraphs in dataset

    def test_embedding_dimension(self, pipeline):
        assert pipeline.embedding_dimension == 384

    def test_query_raw_returns_results(self, pipeline):
        result = pipeline.query_raw("peak load handling")
        assert result.strategy == RetrievalStrategy.RAW
        assert len(result.results) == 3

    def test_query_enhanced_returns_results(self, pipeline):
        result = pipeline.query_enhanced("peak load handling")
        assert result.strategy == RetrievalStrategy.AI_ENHANCED
        assert result.expanded_query is not None
        assert len(result.results) == 3

    def test_raw_finds_load_balancing_chunk(self, pipeline):
        result = pipeline.query_raw("How does the system handle peak load?")
        top_text = result.results[0].text
        assert any(
            kw in top_text.lower()
            for kw in ["load balanc", "peak", "autoscal", "scaling"]
        )

    def test_enhanced_finds_load_balancing_chunk(self, pipeline):
        result = pipeline.query_enhanced("How does the system handle peak load?")
        top_text = result.results[0].text
        assert any(
            kw in top_text.lower()
            for kw in ["load balanc", "peak", "autoscal", "scaling"]
        )

    def test_security_query_finds_security_chunk(self, pipeline):
        result = pipeline.query_raw("What security measures protect user data?")
        texts = " ".join(r.text.lower() for r in result.results)
        assert any(
            kw in texts for kw in ["security", "encrypt", "tls", "rbac"]
        )

    def test_ingest_custom_texts(self):
        p = RAGPipeline(query_expander=MockQueryExpander())
        count = p.ingest(["Custom paragraph one.", "Custom paragraph two."])
        assert count == 2
        assert p.store_size == 2
