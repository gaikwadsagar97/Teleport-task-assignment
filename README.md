# Context-Aware Retrieval Engine

A local RAG (Retrieval-Augmented Generation) pipeline that demonstrates semantic search with two retrieval strategies — **Raw Vector Search** vs **AI-Enhanced Retrieval** with query expansion.

## Project Structure

```
├── .env                          # Google API key for Gemini (optional)
├── requirements.txt              # Python dependencies
├── retrieval_benchmark.md        # Strategy A vs B comparison report
├── README.md                     # This file
├── src/
│   ├── __init__.py
│   ├── embedding.py              # Embedding generation (sentence-transformers)
│   ├── storage.py                # FAISS vector store
│   ├── retrieval.py              # Retrieval logic (Strategy A & B)
│   ├── query_expansion.py        # Mock + real Gemini query expander
│   ├── dataset.py                # 10 technical paragraphs (knowledge base)
│   ├── pipeline.py               # RAG pipeline orchestrator
│   └── benchmark.py              # Benchmarking & comparison output
└── tests/
    ├── __init__.py
    ├── test_embedding.py          # Embedding unit tests
    ├── test_storage.py            # Vector store unit tests
    ├── test_retrieval.py          # Retrieval integration tests
    ├── test_query_expansion.py    # Mock + GCP SDK mock tests
    ├── test_pipeline.py           # End-to-end pipeline tests
    └── test_benchmark.py          # Benchmark output tests
```

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run benchmark (mock query expansion)
python -m src.benchmark

# Run benchmark with real Gemini API
python -m src.benchmark --gemini

# Output as JSON
python -m src.benchmark --json

# Run all tests
pytest tests/ -v
```

## Architecture

### Embedding Module (`src/embedding.py`)
- Uses `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions)
- L2-normalizes all vectors for cosine similarity
- Drop-in replacement for Vertex AI's `textembedding-gecko`

### Vector Storage (`src/storage.py`)
- FAISS `IndexFlatIP` on normalized vectors = cosine similarity
- Supports single and batch insertion
- Returns `SearchResult` objects sorted by descending score

### Retrieval (`src/retrieval.py`)
- **Strategy A:** Embed raw query → search
- **Strategy B:** Expand query → embed expanded text → search

### Query Expansion (`src/query_expansion.py`)
- `MockQueryExpander`: Deterministic expansion rules (for reproducible tests)
- `GeminiQueryExpander`: Real Google Gemini API calls (requires `GOOGLE_API_KEY`)

### Pipeline (`src/pipeline.py`)
- Orchestrates: ingest → embed → store → retrieve
- Single entry point for both strategies

## Tests

42 tests covering:
- Embedding generation and normalization
- Vector store CRUD and search correctness
- Retrieval with both strategies
- Mocked GCP SDK (`TextEmbeddingModel`, `GenerativeModel`)
- End-to-end pipeline integration
- Benchmark output formatting (JSON + table)

## Similarity Metric Choice

**Cosine similarity** — measures directional alignment between embedding vectors, which captures semantic meaning regardless of vector magnitude. Implemented via FAISS inner product on L2-normalized vectors (mathematically equivalent to cosine similarity).

See [`retrieval_benchmark.md`](retrieval_benchmark.md) for detailed analysis and migration guide.
