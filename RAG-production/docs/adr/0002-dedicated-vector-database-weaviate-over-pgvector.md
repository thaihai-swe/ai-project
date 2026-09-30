# ADR 0002: Use Weaviate 1.25+ Dedicated Vector Database Over pgvector

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect, Data Engineering Lead  
**Consulted:** Infrastructure Team, Security Team  
**Informed:** Backend Engineers  

---

## 1. Context and Problem Statement
High-stakes enterprise RAG requires sub-50ms hybrid retrieval across millions of chunks, native support for keyword (BM25) search alongside dense vector (HNSW) search, and strict collection-level tenant isolation.

We evaluated the primary vector storage solutions:
1. **PostgreSQL with `pgvector`**: Single database for both relational metadata and vector embeddings.
2. **Weaviate (1.25+)**: Purpose-built, distributed vector database with native hybrid search and multi-tenancy.
3. **Managed Cloud Vector Services (Pinecone, Qdrant Cloud)**: SaaS-only hosted vector databases.

## 2. Decision
We will use **Weaviate 1.25+** as the dedicated vector database, paired with **PostgreSQL 16** for relational metadata and provenance telemetry.

### Rationale:
* **Native Hybrid Search (Dense HNSW + Sparse BM25)**: Weaviate provides native hybrid search with configurable score fusion (`alpha` parameter) in a single engine. `pgvector` lacks mature native BM25 inverted indexes, requiring complex hacks (e.g. combining Postgres `tsvector` with pgvector cosine distance, which degrades query performance at scale).
* **Native Multi-Tenancy Partitions**: Weaviate supports native collection multi-tenancy (`with_tenant(collection_id)`). Each collection has an isolated physical index in memory and on disk. This guarantees zero cross-collection vector leakage and prevents HNSW graph degradation across multi-tenant workloads.
* **Air-Gapped & Sovereign Deployment**: Unlike Pinecone (SaaS only), Weaviate can be deployed on-premise, in air-gapped defense/banking networks, or within dedicated customer VPCs via Docker/Kubernetes.
* **High-Throughput gRPC Ingestion**: Weaviate's Python client v4 leverages gRPC batch ingestion, providing 5–10x faster indexing throughput during large bulk PDF ingestions compared to REST or PostgreSQL insert statements.

## 3. Consequences

### Positive:
* Superior hybrid retrieval accuracy by natively combining dense semantic vectors with BM25 proper noun matching.
* Guaranteed tenant isolation per collection without complex SQL WHERE filters on massive vector tables.
* Clean separation of concerns: PostgreSQL handles ACID transactions, relational integrity, and JSONB audit logs; Weaviate handles vector similarity and inverted search.

### Negative / Trade-offs:
* Introduces a second stateful database service in the infrastructure deployment stack (`docker-compose.yml` and Kubernetes Helm charts).
* Requires synchronization between PostgreSQL `chunks` records and Weaviate `DocumentChunk` objects (managed through `index_generations` and `index_entries`).
