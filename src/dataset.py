"""
Dataset Module
==============
Provides the technical paragraphs used as the knowledge base.
These simulate documents that would be ingested from a real data source.
"""

TECHNICAL_PARAGRAPHS: list[str] = [
    # 1 — Load balancing & scaling
    (
        "The system employs a multi-tier load balancing architecture to handle "
        "peak traffic. An external Layer-7 load balancer distributes incoming "
        "requests across regional clusters, while internal gRPC load balancers "
        "manage service-to-service communication. Horizontal pod autoscaling "
        "(HPA) monitors CPU and memory utilization, automatically spinning up "
        "additional replicas when thresholds are exceeded. During peak load "
        "events, the platform can scale from 10 to 200 pods within 90 seconds."
    ),
    # 2 — Rate limiting & back-pressure
    (
        "Rate limiting is enforced at the API gateway using a token-bucket "
        "algorithm configured at 1000 requests per second per client. When "
        "the system approaches capacity, adaptive back-pressure mechanisms "
        "activate: non-critical endpoints return 429 status codes while "
        "mission-critical paths maintain priority queuing. Circuit breakers "
        "prevent cascade failures by isolating degraded downstream services."
    ),
    # 3 — Security architecture
    (
        "Security is implemented through a defense-in-depth strategy. All "
        "inter-service communication uses mutual TLS (mTLS) with automatic "
        "certificate rotation every 24 hours. Role-Based Access Control (RBAC) "
        "governs API access, with fine-grained permissions managed through "
        "Open Policy Agent (OPA). Data at rest is encrypted using AES-256-GCM, "
        "and all PII is tokenized before storage using a dedicated vault service."
    ),
    # 4 — Data pipeline
    (
        "The data ingestion pipeline processes approximately 2 million events "
        "per minute using Apache Kafka as the message broker. Stream processing "
        "is handled by Apache Flink jobs that perform real-time aggregation, "
        "deduplication, and enrichment. Batch processing for historical analysis "
        "runs on Apache Spark clusters scheduled via Airflow, processing daily "
        "snapshots of 500 GB of raw data into optimized Parquet files stored "
        "in a data lakehouse architecture."
    ),
    # 5 — Monitoring & observability
    (
        "The observability stack consists of Prometheus for metrics collection, "
        "Grafana for visualization, and Jaeger for distributed tracing. Custom "
        "SLO dashboards track the four golden signals: latency, traffic, errors, "
        "and saturation. Structured logs are shipped to Elasticsearch via "
        "Fluentd, with alerting rules defined in Alertmanager that page on-call "
        "engineers when error rates exceed 0.1% over a 5-minute window."
    ),
    # 6 — Deployment strategy
    (
        "Deployments follow a progressive delivery model using Argo Rollouts. "
        "New versions are first deployed to a canary environment serving 5% of "
        "production traffic. Automated analysis compares error rates, latency "
        "percentiles, and business metrics against the baseline. If all checks "
        "pass after 30 minutes, traffic is gradually shifted using a blue-green "
        "strategy until the new version handles 100% of requests."
    ),
    # 7 — Database architecture
    (
        "The persistence layer uses a polyglot approach: PostgreSQL with Citus "
        "extension for relational data requiring ACID transactions, Redis "
        "Cluster for session management and caching with sub-millisecond "
        "latency, and BigQuery for analytical workloads. Connection pooling "
        "via PgBouncer limits database connections to 500 per node, preventing "
        "resource exhaustion during traffic spikes."
    ),
    # 8 — Caching strategy
    (
        "A multi-layer caching strategy reduces backend load by 70%. The CDN "
        "handles static asset caching with a 24-hour TTL. Application-level "
        "caching uses Redis with write-through invalidation for frequently "
        "accessed data. Query result caching at the API layer stores "
        "pre-computed responses for common request patterns, reducing average "
        "response time from 200ms to 15ms for cached endpoints."
    ),
    # 9 — Disaster recovery
    (
        "The disaster recovery plan targets an RPO of 15 minutes and an RTO of "
        "1 hour. Continuous replication streams data to a standby region using "
        "change data capture (CDC). Automated failover is triggered when health "
        "checks detect sustained failures in the primary region. Monthly DR "
        "drills validate the runbook and measure actual recovery times against "
        "published SLAs."
    ),
    # 10 — CI/CD pipeline
    (
        "The CI/CD pipeline is built on GitHub Actions with self-hosted runners "
        "in GKE. Every pull request triggers unit tests, integration tests, "
        "static analysis (SonarQube), container scanning (Trivy), and SAST "
        "checks. Artifacts are built as multi-arch Docker images, signed with "
        "Cosign, and pushed to Artifact Registry. The median build time is "
        "4 minutes, with a deployment frequency of 15 releases per day."
    ),
]
