# ADR 0006: Integrate Ragas for Continuous Evaluation & CI/CD Regression Gates

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect, QA & Reliability Lead  
**Consulted:** Engineering Team  
**Informed:** Development Team  

---

## 1. Context and Problem Statement
In traditional software engineering, deterministic unit tests (`pytest`) verify whether functions return expected values. In RAG applications, traditional tests are fundamentally incapable of verifying retrieval quality or generative accuracy:
* How do we know if changing the chunk size from 500 to 800 tokens improved or damaged retrieval accuracy?
* How do we ensure that an updated system prompt did not increase hallucinations by 5%?
* How do we provide enterprise buyers with objective, mathematical SLAs on factual reliability?

We evaluated:
1. **Ad-Hoc Manual Spot Checking**: Internal dogfooding and subjective human review.
2. **Generic Static Golden Datasets**: Evaluating fixed test cases without document-specific relevance.
3. **Automated Continuous Evaluation via Ragas**: Generating synthetic golden question benchmarks per collection and enforcing mathematical CI/CD regression gates.

## 2. Decision
We will integrate the **Ragas Evaluation Framework (0.2+)** as the platform's core continuous evaluation engine.

### Rationale:
* **Automated Synthetic Golden Testset Generation**: Upon document ingestion, `ragas.testset.synthesizer` analyzes document structure and automatically generates 50–100 golden question triplets (`{question, ground_truth_context, ground_truth_answer}`) covering factual, multi-hop, and conditional queries.
* **The 4 Core Ragas Metrics**:
  1. `Faithfulness` ($\ge 0.98$): Measures whether all claims in the generated answer are entailed by context.
  2. `Context Precision` ($\ge 0.92$): Measures whether the most relevant chunks are ranked at the top.
  3. `Context Recall` ($\ge 0.94$): Measures whether all necessary facts were retrieved.
  4. `Answer Relevance` ($\ge 0.95$): Measures semantic alignment with the user's intent.
* **Automated CI/CD Regression Gate**:
  - We introduce a pre-deployment verification check (`python -m cli.evaluate_regression`).
  - If a proposed prompt change, chunking strategy tweak, or model upgrade drops Faithfulness by $>1\%$ or Context Precision below $0.90$, deployment is automatically blocked.
* **Defect Root-Cause Diagnosis**: Classifies user thumbs-down feedback into *Retrieval Miss* (low context recall) vs *Generation Hallucination* (low faithfulness).

## 3. Consequences

### Positive:
* Transforms RAG quality from a subjective guess into an objective, mathematical science.
* Protects production from regressions caused by prompt template modifications or library upgrades.
* Provides enterprise audit logs and executive quality dashboards.

### Negative / Trade-offs:
* Synthetic testset generation and benchmark evaluations incur batch LLM API usage during cold-path execution (mitigated by running evaluations asynchronously via Celery).
