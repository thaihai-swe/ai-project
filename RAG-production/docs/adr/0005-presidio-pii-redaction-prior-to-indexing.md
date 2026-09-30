# ADR 0005: In-Process Presidio PII Auto-Redaction Prior to Indexing

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect, Security Officer, Compliance Counsel  
**Consulted:** Infrastructure Team  
**Informed:** Backend Engineers  

---

## 1. Context and Problem Statement
Enterprise documents (contracts, HR records, customer financial statements, due diligence folders) routinely contain sensitive Personally Identifiable Information (PII), such as Social Security Numbers, credit card numbers, personal email addresses, phone numbers, and bank details.

Indexing unredacted PII into vector databases and sending raw PII to third-party LLM inference endpoints introduces catastrophic regulatory risks:
* Violation of GDPR Article 5 (Data Minimization) and Article 17 (Right to Erasure).
* Violation of HIPAA compliance in healthcare and clinical environments.
* Unauthorized internal PII leakage when another user queries the RAG system.

We evaluated:
1. **Third-Party Cloud PII Services**: Calling external APIs (e.g. AWS Comprehend, Google DLP).
2. **Post-Retrieval Scrubbing**: Indexing raw PII and attempting to scrub it only when displaying answers.
3. **Pre-Vectorization In-Process Sanitization via Microsoft Presidio**: Scanning and redacting text immediately upon extraction before chunking or embedding.

## 2. Decision
We will integrate **Microsoft Presidio (Analyzer & Anonymizer 2.2+)** as a mandatory, in-process pipeline stage that runs during document ingestion **before chunking, contextual enrichment, and vector storage**.

### Rationale:
* **Zero Leakage to Vectors and LLM**: By replacing PII entities with structured cryptographic placeholder tokens (`[REDACTED-SSN]`, `[REDACTED-EMAIL]`, `[REDACTED-CARD]`) *before* embedding, the vector database and LLM prompt caches never ingest or persist sensitive personal data.
* **Preserves Semantic Utility**: Semantic vector search remains fully functional over the surrounding context (e.g., *"Find the termination clause executed by [REDACTED-EMAIL]"* still retrieves the correct legal clause).
* **Local In-Process Execution**: Presidio runs locally within the Python environment using spaCy (`en_core_web_sm`) and compiled regex recognizers. Zero customer text is transmitted to external cloud redaction vendors.
* **Full Regulatory Auditability**: Redaction events are permanently recorded in the `pii_detections` relational table for SOC 2 and GDPR compliance audits.

## 3. Consequences

### Positive:
* Satisfies enterprise enterprise data privacy compliance requirements (GDPR, HIPAA, SOC 2).
* Guarantees zero PII leakage into third-party LLM prompt caches or vector stores.
* Runs entirely in-process with zero external API dependencies.

### Negative / Trade-offs:
* Adds approximately 200–500ms of CPU processing time per 10 pages during asynchronous document ingestion.
* Requires bundling the spaCy English NLP model in the ingestion container image.
