"""
Query Expansion Module
======================
Provides both a **mock** and a **real** (Google Gemini) implementation
of query expansion for Strategy B (AI-Enhanced Retrieval).

The mock simulates Vertex AI's GenerativeModel behavior by applying
deterministic rewriting rules so tests are reproducible.

The real implementation uses Google Generative AI (Gemini) via the
API key from the .env file.
"""

from __future__ import annotations

import os
from abc import ABC, abstractmethod

from dotenv import load_dotenv

load_dotenv()


class QueryExpander(ABC):
    """Abstract interface for query expansion."""

    @abstractmethod
    def expand(self, query: str) -> str:
        """Rewrite a user query into an embedding-friendly format."""


class MockQueryExpander(QueryExpander):
    """
    Deterministic mock that simulates Vertex AI's GenerativeModel.

    Mimics the behavior of:
        from vertexai.generative_models import GenerativeModel
        model = GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)

    Rules applied:
        1. Expand abbreviations and add synonyms.
        2. Add related technical terms.
        3. Rephrase as a descriptive passage for better embedding match.
    """

    EXPANSION_MAP: dict[str, str] = {
        "peak load": (
            "How does the system handle peak load, high traffic volume, "
            "auto-scaling, load balancing, horizontal scaling, request "
            "queuing, rate limiting, and capacity planning during traffic spikes?"
        ),
        "security": (
            "What security measures are implemented including authentication, "
            "authorization, encryption at rest and in transit, TLS, RBAC, "
            "input validation, and vulnerability scanning?"
        ),
        "data pipeline": (
            "How is the data pipeline designed for data ingestion, ETL, "
            "stream processing, batch processing, data transformation, "
            "Apache Beam, Dataflow, real-time analytics, and data validation?"
        ),
        "monitoring": (
            "What monitoring and observability tools are used including "
            "metrics collection, distributed tracing, log aggregation, "
            "alerting, SLOs, dashboards, and incident response?"
        ),
        "deployment": (
            "What is the deployment strategy including CI/CD pipelines, "
            "blue-green deployment, canary releases, rolling updates, "
            "container orchestration, Kubernetes, and infrastructure as code?"
        ),
    }

    def expand(self, query: str) -> str:
        query_lower = query.lower()
        for keyword, expansion in self.EXPANSION_MAP.items():
            if keyword in query_lower:
                return expansion
        # Fallback: add generic technical context
        return (
            f"{query} — including system architecture, performance, "
            f"scalability, reliability, fault tolerance, and best practices"
        )


class GeminiQueryExpander(QueryExpander):
    """
    Real query expander using Google GenAI SDK (Gemini).

    Requires GOOGLE_API_KEY in environment / .env file.
    """

    MODEL_NAME = "gemini-2.0-flash"

    def __init__(self) -> None:
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "GOOGLE_API_KEY not found. Set it in .env or environment."
            )
        from google import genai

        self._client = genai.Client(api_key=api_key)

    def expand(self, query: str) -> str:
        prompt = (
            "You are a search-query optimizer. Rewrite the following user "
            "question into an expanded, embedding-friendly passage that "
            "includes synonyms, related technical terms, and context. "
            "Return ONLY the rewritten query, no explanation.\n\n"
            f"Original query: {query}"
        )
        response = self._client.models.generate_content(
            model=self.MODEL_NAME, contents=prompt
        )
        return response.text.strip()
