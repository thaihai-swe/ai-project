# ADR 0001: Adopt Asynchronous Modular Monolith Pattern

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect, Backend Lead  
**Consulted:** Engineering Team  
**Informed:** All Engineers  

---

## 1. Context and Problem Statement
For enterprise RAG systems, the interactive query path requires executing a dense sequence of operations: query classification, query expansion, vector lookup, sparse BM25 lookup, reciprocal rank fusion, cross-encoder reranking, Self-RAG relevance grading, token-by-token LLM generation, and NLI claim entailment verification.

We evaluated two architectural patterns for the backend service:
1. **Microservices Architecture**: Separate network services for ingestion, chunking, retrieval, generation, and verification.
2. **Asynchronous Modular Monolith**: A unified FastAPI application with strict internal domain module encapsulation and Celery workers for out-of-band asynchronous processing.

## 2. Decision
We will adopt the **Asynchronous Modular Monolith** pattern built on Python 3.11+ and FastAPI.

### Rationale:
* **Zero Network Hop Latency**: Distributing retrieval, reranking, and verification across independent microservices would introduce 15–50ms of network serialization (HTTP/JSON or gRPC) at every stage. In a monolithic process, coroutines interact in sub-millisecond in-process memory.
* **Operational Simplicity**: Avoids the operational overhead of service meshes (Istio/Linkerd), distributed tracing overhead, multi-repo version lockstep, and complex distributed transaction rollback.
* **Strict Module Boundaries**: The codebase is partitioned into autonomous modules (`ingestion`, `chunking`, `retrieval`, `reasoning`, `evaluation`) with public facade interfaces, allowing a seamless extraction into microservices in the future if organizational scaling necessitates it.
* **Decoupled Heavy Compute**: Long-running, compute-heavy jobs (PyMuPDF layout parsing, OCR, Presidio PII redaction, HyPE precomputing, and Ragas benchmarks) are offloaded to Celery workers via Redis, preventing event loop blocking on the interactive API.

## 3. Consequences

### Positive:
* Immediate Time-to-First-Token ($< 1.2$s) and total turn latency ($< 3.5$s) achieved by keeping the interactive RAG pipeline in-process.
* Single deployment artifact (Docker container) simplifying CI/CD pipelines and local development environments.
* Transactional atomicity easily managed across relational operations via SQLAlchemy 2.0.

### Negative / Trade-offs:
* All backend code shares a single runtime environment; dependency version conflicts must be resolved at the root `requirements.txt`.
* Horizontal scaling scales the entire API monolith rather than isolated functional sub-components (mitigated by Celery worker pool isolation for background compute).
