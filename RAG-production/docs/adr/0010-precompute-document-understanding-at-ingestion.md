# ADR 0010: Precompute Document Understanding at Ingestion Time

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect, Product Lead  
**Consulted:** Ingestion & Frontend Engineers  
**Informed:** Development Team  

---

## 1. Context and Problem Statement
Enterprise users frequently request instant Studio Knowledge Deliverables (Executive Briefings, Study Guides, FAQ lists, Timelines, Glossaries, Flashcards) across large collections containing tens or hundreds of documents.

If the system attempts to synthesize Studio Deliverables by reading, parsing, and summarizing full document text on-demand:
1. The user encounters a 30–60 second latency bottleneck.
2. The LLM context window quickly overflows when collections exceed 10 documents.
3. Repetitive summarization calls incur high token inference costs.

## 2. Decision
We will precompute and persist structured **Document Understanding** during the asynchronous Celery ingestion workflow:
1. After PyMuPDF text layout extraction and Presidio PII sanitization, a worker executes `DocumentUnderstandingService` using a lightweight fast model (GPT-4o-mini).
2. The model extracts:
   - **Executive Summary**: 2–3 sentence high-level overview.
   - **Topics & Entities**: 3–7 key technical concepts and taxonomy terms.
   - **Section Hierarchy**: Structural list of heading titles and depth levels.
3. The resulting payload is stored directly in `documents.metadata_json["doc_understanding"]`.
4. Studio Launchers synthesize multi-document deliverables directly from these precomputed metadata summaries in $<2$ seconds without re-reading raw source text.

## 3. Consequences

### Positive:
* Reduces Studio Knowledge Product generation latency from $>45$s to $<2$s.
* Prevents context window exhaustion when launching Studio deliverables across 20+ collection documents.
* Powers automatic collection routing, instant Document Library search, and source guide previews.

### Negative / Trade-offs:
* Adds approximately 1.5–2.5 seconds to background ingestion processing time per document.
* Requires storing structured JSON metadata inside PostgreSQL `documents.metadata_json`.
