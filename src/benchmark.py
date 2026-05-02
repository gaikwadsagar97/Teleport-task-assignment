"""
Benchmarking Module
===================
Compares Strategy A (Raw Vector Search) vs Strategy B (AI-Enhanced Retrieval)
and outputs a structured comparison report in both JSON and table format.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import List

from tabulate import tabulate

from src.pipeline import RAGPipeline
from src.retrieval import RetrievalResult


@dataclass(frozen=True)
class ChunkResult:
    """Single chunk hit for serialization."""

    rank: int
    score: float
    text_preview: str  # first 120 chars


@dataclass(frozen=True)
class QueryComparison:
    """Side-by-side comparison for one query."""

    query: str
    expanded_query: str | None
    strategy_a_results: List[ChunkResult]
    strategy_b_results: List[ChunkResult]


def _to_chunk_results(result: RetrievalResult) -> List[ChunkResult]:
    return [
        ChunkResult(
            rank=i + 1,
            score=round(hit.score, 4),
            text_preview=hit.text[:120] + ("…" if len(hit.text) > 120 else ""),
        )
        for i, hit in enumerate(result.results)
    ]


BENCHMARK_QUERIES: List[str] = [
    "How does the system handle peak load?",
    "What security measures protect user data?",
    "Describe the data pipeline architecture.",
    "How is the system monitored for failures?",
    "What is the deployment and release process?",
]


def run_benchmark(
    pipeline: RAGPipeline | None = None,
    queries: List[str] | None = None,
    use_gemini: bool = False,
) -> List[QueryComparison]:
    """
    Execute the benchmark and return structured comparisons.

    Args:
        pipeline: Optional pre-configured pipeline (uses defaults if None).
        queries: Optional custom queries (uses BENCHMARK_QUERIES if None).
        use_gemini: If True and no pipeline given, use real Gemini expander.

    Returns:
        List of QueryComparison objects.
    """
    if pipeline is None:
        pipeline = RAGPipeline(use_gemini=use_gemini)
        pipeline.ingest()

    test_queries = queries or BENCHMARK_QUERIES
    comparisons: List[QueryComparison] = []

    for query in test_queries:
        result_a = pipeline.query_raw(query, top_k=3)
        result_b = pipeline.query_enhanced(query, top_k=3)

        comparisons.append(
            QueryComparison(
                query=query,
                expanded_query=result_b.expanded_query,
                strategy_a_results=_to_chunk_results(result_a),
                strategy_b_results=_to_chunk_results(result_b),
            )
        )

    return comparisons


def comparisons_to_json(comparisons: List[QueryComparison]) -> str:
    """Serialize comparisons to pretty JSON."""
    data = []
    for comp in comparisons:
        data.append(
            {
                "query": comp.query,
                "expanded_query": comp.expanded_query,
                "strategy_a": [
                    {"rank": c.rank, "score": c.score, "preview": c.text_preview}
                    for c in comp.strategy_a_results
                ],
                "strategy_b": [
                    {"rank": c.rank, "score": c.score, "preview": c.text_preview}
                    for c in comp.strategy_b_results
                ],
            }
        )
    return json.dumps(data, indent=2)


def comparisons_to_table(comparisons: List[QueryComparison]) -> str:
    """Format comparisons as a readable ASCII table."""
    output_parts: List[str] = []

    for comp in comparisons:
        output_parts.append(f"\n{'='*90}")
        output_parts.append(f"QUERY: {comp.query}")
        if comp.expanded_query:
            output_parts.append(f"EXPANDED: {comp.expanded_query[:150]}...")
        output_parts.append("-" * 90)

        rows = []
        for a, b in zip(comp.strategy_a_results, comp.strategy_b_results):
            rows.append(
                [
                    a.rank,
                    a.score,
                    a.text_preview[:60] + "…",
                    b.score,
                    b.text_preview[:60] + "…",
                ]
            )

        table = tabulate(
            rows,
            headers=["Rank", "Score A", "Strategy A Preview", "Score B", "Strategy B Preview"],
            tablefmt="grid",
            floatfmt=".4f",
        )
        output_parts.append(table)

    return "\n".join(output_parts)


# ── CLI entry point ────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="RAG Benchmark Runner")
    parser.add_argument(
        "--gemini",
        action="store_true",
        help="Use real Gemini API for query expansion (requires GOOGLE_API_KEY)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON instead of table",
    )
    args = parser.parse_args()

    print("🚀 Ingesting dataset and running benchmark...\n")
    results = run_benchmark(use_gemini=args.gemini)

    if args.json:
        print(comparisons_to_json(results))
    else:
        print(comparisons_to_table(results))

    print(f"\n✅ Benchmark complete — {len(results)} queries compared.")
