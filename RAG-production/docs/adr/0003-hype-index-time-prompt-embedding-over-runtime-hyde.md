# ADR 0003: Adopt HyPE (Index-Time Prompt Embeddings) Over Runtime HyDE

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect, AI Research Lead  
**Consulted:** Engineering Team  
**Informed:** Development Team  

---

## 1. Context and Problem Statement
Standard dense retrieval suffers from **query-document stylistic asymmetry**: user queries are short, interrogative, and ambiguous (*"What are the payment terms?"*), while target document chunks are long, declarative, and dense (*"The customer shall remit payment within 30 days of invoice issuance..."*). This semantic gap degrades vector similarity precision.

Two primary techniques bridge this semantic gap:
1. **HyDE (Hypothetical Document Embeddings)**: At query time, call an LLM to generate a hypothetical passage, embed that passage, and search for similar real passages.
2. **HyPE (Hypothetical Prompt Embeddings)**: At indexing time, call an LLM to precompute 3–5 representative questions that the chunk directly answers, embed those questions, and store them alongside the chunk. At query time, match the user's question directly against precomputed question vectors.

## 2. Decision
We will adopt **HyPE (Hypothetical Prompt Embeddings)** as our primary prompt-matching retrieval strategy, precomputed asynchronously during ingestion. HyDE will remain strictly as a secondary fallback for abstract, exploratory queries.

### Rationale:
* **0ms Runtime Latency Overhead**: HyDE requires a synchronous LLM generation call at query time, adding 800ms–1500ms of latency before retrieval even begins. HyPE shifts 100% of this LLM compute to background Celery workers during document ingestion. Query-time retrieval is a standard, sub-15ms vector nearest-neighbor lookup.
* **Higher Precision and Recall**: Academic and industry benchmarks demonstrate that question-to-question matching via HyPE yields a **+42% improvement in context precision** and a **+45% improvement in claim recall** because vectors occupy identical semantic manifolds (interrogative question vector vs interrogative question vector).
* **Deterministic Cost Structure**: HyPE is computed once per chunk. In high-traffic enterprise environments where thousands of users query the same corporate knowledge base, HyPE drastically reduces operational inference costs compared to invoking HyDE on every user query.

## 3. Consequences

### Positive:
* Eliminates the query-document semantic gap with zero user-perceptible latency penalty.
* Enables surgical recall of specific factual numbers and conditional clauses.
* Offloads prompt generation compute to asynchronous background workers.

### Negative / Trade-offs:
* Increases document ingestion time slightly (an additional batch LLM call per chunk during ingestion).
* Increases Weaviate vector count by 3x–5x per chunk (well within Weaviate's multi-million vector scale capabilities).
