"""
Vector Storage Module
=====================
Lightweight local vector store using FAISS for similarity search.

In production, this would be replaced with:
    Vertex AI Vector Search (formerly Matching Engine)
    which provides managed, scalable approximate nearest-neighbor search.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple

import faiss
import numpy as np


@dataclass(frozen=True)
class StoredChunk:
    """Immutable record of an indexed text chunk."""

    chunk_id: int
    text: str


@dataclass(frozen=True)
class SearchResult:
    """Immutable container for a single search hit."""

    chunk_id: int
    text: str
    score: float  # cosine similarity (higher = more similar)


class VectorStore:
    """
    FAISS-backed vector store with cosine similarity.

    Uses an Inner-Product index on L2-normalized vectors,
    which is equivalent to cosine similarity.
    """

    def __init__(self, dimension: int) -> None:
        self._dimension = dimension
        # Inner product on normalized vectors == cosine similarity
        self._index = faiss.IndexFlatIP(dimension)
        self._chunks: List[StoredChunk] = []

    # ── public API ──────────────────────────────────────────────

    @property
    def size(self) -> int:
        return self._index.ntotal

    @property
    def dimension(self) -> int:
        return self._dimension

    def add(self, text: str, vector: np.ndarray) -> int:
        """Add a single chunk. Returns the assigned chunk_id."""
        chunk_id = len(self._chunks)
        vec = np.array(vector, dtype=np.float32).reshape(1, -1)
        faiss.normalize_L2(vec)  # ensure unit norm for cosine sim
        self._index.add(vec)
        self._chunks.append(StoredChunk(chunk_id=chunk_id, text=text))
        return chunk_id

    def add_batch(
        self, texts: List[str], vectors: np.ndarray
    ) -> List[int]:
        """Add multiple chunks at once. Returns list of chunk_ids."""
        ids: List[int] = []
        vecs = np.array(vectors, dtype=np.float32)
        faiss.normalize_L2(vecs)
        start_id = len(self._chunks)
        self._index.add(vecs)
        for i, text in enumerate(texts):
            cid = start_id + i
            self._chunks.append(StoredChunk(chunk_id=cid, text=text))
            ids.append(cid)
        return ids

    def search(
        self, query_vector: np.ndarray, top_k: int = 3
    ) -> List[SearchResult]:
        """
        Retrieve the top-k most similar chunks by cosine similarity.

        Args:
            query_vector: The embedding of the search query.
            top_k: Number of results to return.

        Returns:
            List of SearchResult ordered by descending similarity.
        """
        vec = np.array(query_vector, dtype=np.float32).reshape(1, -1)
        faiss.normalize_L2(vec)
        scores, indices = self._index.search(vec, min(top_k, self.size))

        results: List[SearchResult] = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            chunk = self._chunks[idx]
            results.append(
                SearchResult(chunk_id=chunk.chunk_id, text=chunk.text, score=float(score))
            )
        return results

    def get_all_chunks(self) -> List[StoredChunk]:
        """Return all stored chunks (read-only snapshot)."""
        return list(self._chunks)
