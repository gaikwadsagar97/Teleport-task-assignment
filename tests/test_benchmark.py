"""Tests for the Benchmarking module."""

import json

import pytest

from src.benchmark import (
    QueryComparison,
    comparisons_to_json,
    comparisons_to_table,
    run_benchmark,
)
from src.pipeline import RAGPipeline
from src.query_expansion import MockQueryExpander


@pytest.fixture(scope="module")
def comparisons():
    """Run benchmark once for all tests in this module."""
    pipeline = RAGPipeline(query_expander=MockQueryExpander())
    pipeline.ingest()
    return run_benchmark(pipeline=pipeline)


class TestBenchmark:
    """Tests for benchmark execution and output formatting."""

    def test_benchmark_returns_comparisons(self, comparisons):
        assert len(comparisons) == 5
        assert all(isinstance(c, QueryComparison) for c in comparisons)

    def test_each_comparison_has_results(self, comparisons):
        for comp in comparisons:
            assert len(comp.strategy_a_results) == 3
            assert len(comp.strategy_b_results) == 3

    def test_expanded_query_is_populated(self, comparisons):
        for comp in comparisons:
            assert comp.expanded_query is not None
            assert len(comp.expanded_query) > len(comp.query)

    def test_json_output_is_valid(self, comparisons):
        json_str = comparisons_to_json(comparisons)
        data = json.loads(json_str)
        assert isinstance(data, list)
        assert len(data) == 5
        assert "strategy_a" in data[0]
        assert "strategy_b" in data[0]

    def test_table_output_is_string(self, comparisons):
        table = comparisons_to_table(comparisons)
        assert isinstance(table, str)
        assert "QUERY" in table
        assert "Score A" in table

    def test_custom_queries(self):
        pipeline = RAGPipeline(query_expander=MockQueryExpander())
        pipeline.ingest()
        results = run_benchmark(
            pipeline=pipeline,
            queries=["How does caching work?"],
        )
        assert len(results) == 1
