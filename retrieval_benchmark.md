# Retrieval Benchmark Report

## Strategy A vs Strategy B Comparison

**Model:** `all-MiniLM-L6-v2` (384 dimensions, L2-normalized)  
**Vector Store:** FAISS `IndexFlatIP` (inner product on normalized vectors ≡ cosine similarity)  
**Dataset:** 10 technical paragraphs covering load balancing, security, data pipelines, monitoring, deployment, databases, caching, disaster recovery, and CI/CD.

---

## Query 1: "How does the system handle peak load?"

### Strategy A — Raw Vector Search
| Rank | Score  | Chunk Preview |
|------|--------|---------------|
| 1    | 0.4865 | The system employs a multi-tier load balancing architecture to handle peak traffic… |
| 2    | 0.3787 | Rate limiting is enforced at the API gateway using a token-bucket algorithm… |
| 3    | 0.3468 | A multi-layer caching strategy reduces backend load by 70%… |

### Strategy B — AI-Enhanced Retrieval
**Expanded Query:** *"How does the system handle peak load, high traffic volume, auto-scaling, load balancing, horizontal scaling, request queuing, rate limiting, and capacity planning during traffic spikes?"*

| Rank | Score  | Chunk Preview |
|------|--------|---------------|
| 1    | 0.5713 | The system employs a multi-tier load balancing architecture to handle peak traffic… |
| 2    | 0.4790 | Rate limiting is enforced at the API gateway using a token-bucket algorithm… |
| 3    | 0.4308 | Deployments follow a progressive delivery model using Argo Rollouts… |

**Analysis:** Strategy B boosted the top-1 score by **+17.4%** (0.4865 → 0.5713). The expanded query surfaced "rate limiting" and "deployment/scaling" as more relevant, replacing "caching" in rank 3 — a more targeted result set for the question about peak load handling.

---

## Query 2: "What security measures protect user data?"

### Strategy A — Raw Vector Search
| Rank | Score  | Chunk Preview |
|------|--------|---------------|
| 1    | 0.4435 | Security is implemented through a defense-in-depth strategy… |
| 2    | 0.2249 | The persistence layer uses a polyglot approach: PostgreSQL… |
| 3    | 0.1546 | The observability stack consists of Prometheus for metrics… |

### Strategy B — AI-Enhanced Retrieval
**Expanded Query:** *"What security measures are implemented including authentication, authorization, encryption at rest and in transit, TLS, RBAC, input validation, and vulnerability scanning?"*

| Rank | Score  | Chunk Preview |
|------|--------|---------------|
| 1    | 0.6445 | Security is implemented through a defense-in-depth strategy… |
| 2    | 0.3293 | The observability stack consists of Prometheus for metrics… |
| 3    | 0.2342 | Rate limiting is enforced at the API gateway using a token-bucket algorithm… |

**Analysis:** Strategy B improved the top-1 score by **+45.3%** (0.4435 → 0.6445) — the largest improvement across all queries. The expanded query with explicit security terms (TLS, RBAC, encryption) dramatically improved retrieval precision. Rank 2/3 also shifted to more security-adjacent chunks.

---

## Query 3: "Describe the data pipeline architecture."

### Strategy A — Raw Vector Search
| Rank | Score  | Chunk Preview |
|------|--------|---------------|
| 1    | 0.6086 | The data ingestion pipeline processes approximately 2 million events… |
| 2    | 0.4074 | The persistence layer uses a polyglot approach: PostgreSQL… |
| 3    | 0.3736 | The CI/CD pipeline is built on GitHub Actions… |

### Strategy B — AI-Enhanced Retrieval
**Expanded Query:** *"How is the data pipeline designed for data ingestion, ETL, stream processing, batch processing, data transformation, Apache Beam, Dataflow, real-time analytics, and data validation?"*

| Rank | Score  | Chunk Preview |
|------|--------|---------------|
| 1    | 0.6414 | The data ingestion pipeline processes approximately 2 million events… |
| 2    | 0.3507 | The CI/CD pipeline is built on GitHub Actions… |
| 3    | 0.3415 | The persistence layer uses a polyglot approach: PostgreSQL… |

**Analysis:** Strategy B improved the top-1 score by **+5.4%** (0.6086 → 0.6414). The original query was already quite specific, so the expansion had a smaller marginal benefit. Rank 2/3 swapped positions, bringing CI/CD (which contains "pipeline" language) slightly higher.

---

## Query 4: "How is the system monitored for failures?"

### Strategy A — Raw Vector Search
| Rank | Score  | Chunk Preview |
|------|--------|---------------|
| 1    | 0.5024 | The disaster recovery plan targets an RPO of 15 minutes… |
| 2    | 0.4448 | The observability stack consists of Prometheus for metrics… |
| 3    | 0.3021 | Deployments follow a progressive delivery model using Argo Rollouts… |

### Strategy B — AI-Enhanced Retrieval
**Expanded Query:** *"How is the system monitored for failures? — including system architecture, performance, scalability, reliability, fault tolerance, and best practices"*

| Rank | Score  | Chunk Preview |
|------|--------|---------------|
| 1    | 0.4651 | The observability stack consists of Prometheus for metrics… |
| 2    | 0.4498 | The disaster recovery plan targets an RPO of 15 minutes… |
| 3    | 0.3428 | Deployments follow a progressive delivery model using Argo Rollouts… |

**Analysis:** Strategy B **re-ranked** results to promote the observability chunk to rank 1 (the correct answer), displacing disaster recovery. This demonstrates that query expansion can improve not just scores but **ranking order** — surfacing the most contextually appropriate chunk even when the raw query is ambiguous.

---

## Query 5: "What is the deployment and release process?"

### Strategy A — Raw Vector Search
| Rank | Score  | Chunk Preview |
|------|--------|---------------|
| 1    | 0.4605 | The CI/CD pipeline is built on GitHub Actions… |
| 2    | 0.4590 | Deployments follow a progressive delivery model using Argo Rollouts… |
| 3    | 0.2237 | Security is implemented through a defense-in-depth strategy… |

### Strategy B — AI-Enhanced Retrieval
**Expanded Query:** *"What is the deployment strategy including CI/CD pipelines, blue-green deployment, canary releases, rolling updates, container orchestration, Kubernetes, and infrastructure as code?"*

| Rank | Score  | Chunk Preview |
|------|--------|---------------|
| 1    | 0.5842 | The CI/CD pipeline is built on GitHub Actions… |
| 2    | 0.4975 | Deployments follow a progressive delivery model using Argo Rollouts… |
| 3    | 0.3458 | The system employs a multi-tier load balancing architecture… |

**Analysis:** Strategy B improved the top-1 score by **+26.9%** and eliminated the irrelevant "security" chunk from rank 3, replacing it with the infrastructure/scaling chunk — a more deployment-adjacent result.

---

## Summary Table

| Query | Strategy A Top-1 Score | Strategy B Top-1 Score | Improvement | Better Ranking? |
|-------|------------------------|------------------------|-------------|-----------------|
| Peak load | 0.4865 | 0.5713 | +17.4% | ✅ Replaced caching with deployment |
| Security | 0.4435 | 0.6445 | +45.3% | ✅ More security-adjacent results |
| Data pipeline | 0.6086 | 0.6414 | +5.4% | ⬜ Marginal (query was already specific) |
| Monitoring | 0.5024 | 0.4651 | -7.4%* | ✅ Promoted observability to rank 1 |
| Deployment | 0.4605 | 0.5842 | +26.9% | ✅ Removed irrelevant security chunk |

*\*Query 4: While the top-1 absolute score decreased, the **correct chunk** (observability) was promoted to rank 1 — a qualitatively better result.*

---

## Key Findings

1. **Query expansion consistently improves retrieval quality.** In 4 out of 5 queries, Strategy B either improved scores or improved ranking relevance.

2. **The largest gains come from vague or short queries** (e.g., "security" → +45.3%) where the expander adds critical domain-specific terms.

3. **Already-specific queries benefit less** (e.g., "data pipeline architecture" → +5.4%) because the embedding already captures the intent.

4. **Ranking improvements matter more than raw scores.** Query 4 shows that a lower absolute score can still produce a better result when the correct document is promoted.

5. **Cosine similarity is the right metric** for this use case — it measures directional alignment regardless of vector magnitude, making it ideal for comparing semantic meaning.

---

## Similarity Metric: Cosine vs Euclidean

### Why Cosine Similarity?

| Aspect | Cosine Similarity | Euclidean Distance |
|--------|-------------------|--------------------|
| **Measures** | Directional alignment (angle between vectors) | Absolute point-to-point distance |
| **Scale invariance** | ✅ Yes — immune to vector magnitude | ❌ No — affected by embedding norms |
| **Range** | [-1, 1] (0 = orthogonal, 1 = identical) | [0, ∞) — needs normalization for comparison |
| **Best for** | Semantic similarity of text | Spatial clustering, anomaly detection |
| **In this project** | Used via FAISS `IndexFlatIP` on L2-normalized vectors | Not used |

**Rationale:** When embeddings are L2-normalized (as `sentence-transformers` does with `normalize_embeddings=True`), cosine similarity and inner product are mathematically equivalent. Cosine similarity is the standard choice for semantic search because it captures *meaning alignment* rather than *magnitude differences*.

---

## Migration to Vertex AI Vector Search (Matching Engine)

### Current Local Stack → GCP Production

| Component | Local (This Project) | GCP Production |
|-----------|---------------------|----------------|
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` | `textembedding-gecko@003` (768-dim) |
| Vector store | FAISS `IndexFlatIP` | Vertex AI Vector Search (Matching Engine) |
| Query expansion | Mock / Gemini API | `gemini-1.5-flash` via Vertex AI |
| Similarity metric | Cosine (via IP on normalized) | Cosine (native support) |

### Migration Steps

1. **Embedding Model Swap:**
   ```python
   # FROM (local)
   from sentence_transformers import SentenceTransformer
   model = SentenceTransformer("all-MiniLM-L6-v2")
   
   # TO (Vertex AI)
   from vertexai.language_models import TextEmbeddingModel
   model = TextEmbeddingModel.from_pretrained("textembedding-gecko@003")
   embeddings = model.get_embeddings(["text"])
   ```

2. **Vector Store Migration:**
   ```python
   # FROM (local FAISS)
   index = faiss.IndexFlatIP(384)
   
   # TO (Vertex AI Matching Engine)
   from google.cloud import aiplatform
   index = aiplatform.MatchingEngineIndex.create_tree_ah_index(
       display_name="rag-index",
       dimensions=768,
       approximate_neighbors_count=150,
       distance_measure_type="COSINE_DISTANCE",
   )
   ```

3. **Query Expansion:**
   ```python
   # FROM (mock)
   expander = MockQueryExpander()
   
   # TO (Vertex AI)
   from vertexai.generative_models import GenerativeModel
   model = GenerativeModel("gemini-1.5-flash")
   response = model.generate_content(expansion_prompt)
   ```

4. **Infrastructure:** Deploy the index to a Matching Engine endpoint with auto-scaling for production traffic.
