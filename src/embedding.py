"""
Embedding Module
================
Generates vector embeddings from text using sentence-transformers.
Simulates Vertex AI's textembedding-gecko behavior locally.

In production, this would be replaced with:
    from vertexai.language_models import TextEmbeddingModel
    model = TextEmbeddingModel.from_pretrained("textembedding-gecko@003")
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

import numpy as np
from sentence_transformers import SentenceTransformer


@dataclass(frozen=True)
class EmbeddingResult:
    """Immutable container for an embedding result."""

    text: str
    vector: np.ndarray


class EmbeddingService:
    """
    Wraps a SentenceTransformer model to produce embeddings.

    Mirrors the interface of Vertex AI's TextEmbeddingModel so that
    migrating to GCP requires only swapping this class.
    """

    DEFAULT_MODEL = "all-MiniLM-L6-v2"  # 384-dim, fast, good quality

    def __init__(self, model_name: str | None = None) -> None:
        self._model_name = model_name or self.DEFAULT_MODEL
        self._model = SentenceTransformer(self._model_name)
        self._dimension: int = self._model.get_embedding_dimension()

    # ── public API ──────────────────────────────────────────────

    @property
    def dimension(self) -> int:
        return self._dimension

    @property
    def model_name(self) -> str:
        return self._model_name

    def embed_text(self, text: str) -> EmbeddingResult:
        """Embed a single text string."""
        vector = self._model.encode(text, normalize_embeddings=True)
        return EmbeddingResult(text=text, vector=np.array(vector, dtype=np.float32))

    def embed_texts(self, texts: List[str]) -> List[EmbeddingResult]:
        """Embed a batch of text strings (more efficient than one-by-one)."""
        vectors = self._model.encode(texts, normalize_embeddings=True)
        return [
            EmbeddingResult(text=t, vector=np.array(v, dtype=np.float32))
            for t, v in zip(texts, vectors)
        ]
