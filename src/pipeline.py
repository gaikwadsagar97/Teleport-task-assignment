"""
RAG Pipeline Orchestrator
=========================
Manages the full lifecycle: ingest → embed → store → retrieve.
Ties together Embedding, Storage, Retrieval, and Query Expansion.
"""

from __future__ import annotations

from typing import List

from src.dataset import TECHNICAL_PARAGRAPHS
from src.embedding import EmbeddingService
from src.query_expansion import (
    GeminiQueryExpander,
    MockQueryExpander,
    QueryExpander,
)
from src.retrieval import RetrievalResult, RetrievalService
from src.storage import VectorStore


class RAGPipeline:
    """
    End-to-end Retrieval-Augmented Generation pipeline.

    Usage:
        pipeline = RAGPipeline()
        pipeline.ingest(TECHNICAL_PARAGRAPHS)
        result_a = pipeline.query_raw("How does the system handle peak load?")
        result_b = pipeline.query_enhanced("How does the system handle peak load?")
    """

    def __init__(
        self,
        embedding_model: str | None = None,
        query_expander: QueryExpander | None = None,
        use_gemini: bool = False,
    ) -> None:
        self._embedding_service = EmbeddingService(model_name=embedding_model)
        self._vector_store = VectorStore(
            dimension=self._embedding_service.dimension
        )
        self._retrieval_service = RetrievalService(
            embedding_service=self._embedding_service,
            vector_store=self._vector_store,
        )

        if query_expander is not None:
            self._expander = query_expander
        elif use_gemini:
            self._expander = GeminiQueryExpander()
        else:
            self._expander = MockQueryExpander()

    # ── Ingestion ──────────────────────────────────────────────

    def ingest(self, texts: List[str] | None = None) -> int:
        """
        Embed and store text chunks.  Uses the built-in dataset
        if no texts are provided.

        Returns:
            Number of chunks ingested.
        """
        paragraphs = texts or TECHNICAL_PARAGRAPHS
        results = self._embedding_service.embed_texts(paragraphs)
        for res in results:
            self._vector_store.add(text=res.text, vector=res.vector)
        return len(paragraphs)

    # ── Retrieval ──────────────────────────────────────────────

    def query_raw(self, query: str, top_k: int = 3) -> RetrievalResult:
        """Strategy A — Raw Vector Search."""
        return self._retrieval_service.search_raw(query, top_k=top_k)

    def query_enhanced(self, query: str, top_k: int = 3) -> RetrievalResult:
        """Strategy B — AI-Enhanced Retrieval with query expansion."""
        expanded = self._expander.expand(query)
        return self._retrieval_service.search_enhanced(
            query, expanded_query=expanded, top_k=top_k
        )

    # ── Accessors ──────────────────────────────────────────────

    @property
    def store_size(self) -> int:
        return self._vector_store.size

    @property
    def embedding_dimension(self) -> int:
        return self._embedding_service.dimension

    @property
    def expander(self) -> QueryExpander:
        return self._expander
