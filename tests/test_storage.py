"""Tests for the Vector Storage module."""

import numpy as np
import pytest

from src.storage import SearchResult, StoredChunk, VectorStore


@pytest.fixture
def store():
    """Fresh 4-dimensional vector store for testing."""
    return VectorStore(dimension=4)


def _normalized(vec):
    """Helper to create a normalized vector."""
    v = np.array(vec, dtype=np.float32)
    return v / np.linalg.norm(v)


class TestVectorStore:
    """Unit tests for VectorStore."""

    def test_initial_size_is_zero(self, store):
        assert store.size == 0

    def test_dimension_matches(self, store):
        assert store.dimension == 4

    def test_add_single_chunk(self, store):
        vec = _normalized([1, 0, 0, 0])
        chunk_id = store.add("test chunk", vec)
        assert chunk_id == 0
        assert store.size == 1

    def test_add_batch(self, store):
        vecs = np.array([
            _normalized([1, 0, 0, 0]),
            _normalized([0, 1, 0, 0]),
        ], dtype=np.float32)
        ids = store.add_batch(["chunk A", "chunk B"], vecs)
        assert ids == [0, 1]
        assert store.size == 2

    def test_search_returns_correct_type(self, store):
        store.add("chunk", _normalized([1, 0, 0, 0]))
        results = store.search(_normalized([1, 0, 0, 0]), top_k=1)
        assert len(results) == 1
        assert isinstance(results[0], SearchResult)

    def test_search_finds_most_similar(self, store):
        store.add("north", _normalized([1, 0, 0, 0]))
        store.add("east", _normalized([0, 1, 0, 0]))
        store.add("south", _normalized([-1, 0, 0, 0]))

        results = store.search(_normalized([0.9, 0.1, 0, 0]), top_k=1)
        assert results[0].text == "north"

    def test_search_returns_descending_scores(self, store):
        store.add("a", _normalized([1, 0, 0, 0]))
        store.add("b", _normalized([0.7, 0.7, 0, 0]))
        store.add("c", _normalized([0, 1, 0, 0]))

        results = store.search(_normalized([1, 0, 0, 0]), top_k=3)
        scores = [r.score for r in results]
        assert scores == sorted(scores, reverse=True)

    def test_search_top_k_limits_results(self, store):
        for i in range(10):
            store.add(f"chunk-{i}", _normalized([1, 0, 0, 0]))
        results = store.search(_normalized([1, 0, 0, 0]), top_k=3)
        assert len(results) == 3

    def test_get_all_chunks(self, store):
        store.add("first", _normalized([1, 0, 0, 0]))
        store.add("second", _normalized([0, 1, 0, 0]))
        chunks = store.get_all_chunks()
        assert len(chunks) == 2
        assert all(isinstance(c, StoredChunk) for c in chunks)
