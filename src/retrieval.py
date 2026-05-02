"""
Retrieval Module
================
Orchestrates embedding + vector search to retrieve relevant text chunks.

Supports two strategies:
    Strategy A – Raw Vector Search (direct embedding similarity)
    Strategy B – AI-Enhanced Retrieval (query expansion before search)
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import List

from src.embedding import EmbeddingService
from src.storage import SearchResult, VectorStore


class RetrievalStrategy(str, Enum):
    RAW = "raw_vector_search"
    AI_ENHANCED = "ai_enhanced_retrieval"


@dataclass(frozen=True)
class RetrievalResult:
    """Immutable container for a retrieval response."""

    query: str
    strategy: RetrievalStrategy
    expanded_query: str | None  # only set for Strategy B
    results: List[SearchResult]


class RetrievalService:
    """
    Performs semantic retrieval over a VectorStore.

    Strategy A: embed the raw user query → search.
    Strategy B: expand/rewrite the query first → embed → search.
    """

    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_store: VectorStore,
    ) -> None:
        self._embedding = embedding_service
        self._store = vector_store

    # ── Strategy A: Raw Vector Search ─────────────────────────

    def search_raw(self, query: str, top_k: int = 3) -> RetrievalResult:
        """Direct embedding-based similarity search."""
        emb = self._embedding.embed_text(query)
        hits = self._store.search(emb.vector, top_k=top_k)
        return RetrievalResult(
            query=query,
            strategy=RetrievalStrategy.RAW,
            expanded_query=None,
            results=hits,
        )

    # ── Strategy B: AI-Enhanced Retrieval ─────────────────────

    def search_enhanced(
        self, query: str, expanded_query: str, top_k: int = 3
    ) -> RetrievalResult:
        """
        Search using an expanded/rewritten query produced by a
        generative model (or mock).  The caller supplies the
        expanded_query so this layer stays model-agnostic.
        """
        emb = self._embedding.embed_text(expanded_query)
        hits = self._store.search(emb.vector, top_k=top_k)
        return RetrievalResult(
            query=query,
            strategy=RetrievalStrategy.AI_ENHANCED,
            expanded_query=expanded_query,
            results=hits,
        )
