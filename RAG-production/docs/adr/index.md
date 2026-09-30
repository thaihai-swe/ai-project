# Architecture Decision Records (ADR) Index

This directory contains the formal record of all significant architectural, technical, and security decisions governing the **Enterprise Grounded Knowledge Base & RAG Platform ("NotebookLM Pro")**.

| ADR ID | Title | Status | Date | Area |
| :--- | :--- | :---: | :---: | :--- |
| **[ADR 0000](./0000-use-architecture-decision-records.md)** | Use Architecture Decision Records (ADRs) | Accepted | 2025-09-30 | Governance |
| **[ADR 0001](./0001-asynchronous-modular-monolith-pattern.md)** | Adopt Asynchronous Modular Monolith Pattern | Accepted | 2025-09-30 | Architecture |
| **[ADR 0002](./0002-dedicated-vector-database-weaviate-over-pgvector.md)** | Dedicated Vector Database (Weaviate 1.25+) Over pgvector | Accepted | 2025-09-30 | Database |
| **[ADR 0003](./0003-hype-index-time-prompt-embedding-over-runtime-hyde.md)** | Adopt HyPE (Index-Time Prompt Embeddings) Over Runtime HyDE | Accepted | 2025-09-30 | Retrieval |
| **[ADR 0004](./0004-formal-nli-entailment-gate-for-zero-hallucination.md)** | Implement Formal NLI Entailment Gate for Zero-Hallucination | Accepted | 2025-09-30 | Reliability |
| **[ADR 0005](./0005-presidio-pii-redaction-prior-to-indexing.md)** | In-Process Presidio PII Auto-Redaction Prior to Indexing | Accepted | 2025-09-30 | Security / Privacy |
| **[ADR 0006](./0006-ragas-continuous-evaluation-and-cicd-regression-gate.md)** | Integrate Ragas for Continuous Evaluation & CI/CD Regression Gates | Accepted | 2025-09-30 | Quality / Evaluation |
| **[ADR 0007](./0007-in-process-flashrank-reranker-over-remote-service.md)** | In-Process FlashRank Cross-Encoder Over Remote Services | Accepted | 2025-09-30 | Retrieval / AI |
| **[ADR 0008](./0008-server-sent-events-over-websockets-for-streaming.md)** | Use Server-Sent Events (SSE) Over WebSockets for Chat Streaming | Accepted | 2025-09-30 | Protocol / Frontend |
| **[ADR 0009](./0009-implicit-provenance-recovery-fallback.md)** | Adopt Implicit Provenance Recovery Fallback for Uncited Claims | Accepted | 2025-09-30 | Grounding / Citation |
| **[ADR 0010](./0010-precompute-document-understanding-at-ingestion.md)** | Precompute Document Understanding at Ingestion Time | Accepted | 2025-09-30 | Ingestion / Studio |

---
*(Registry maintained in accordance with ADR 0000)*
