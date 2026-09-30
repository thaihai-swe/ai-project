# ADR 0009: Adopt Implicit Provenance Recovery Fallback for Uncited Claims

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect, AI Safety Lead  
**Consulted:** RAG Engineering Team  
**Informed:** Development Team  

---

## 1. Context and Problem Statement
In zero-hallucination enterprise RAG systems, strict prompting mandates that every generated factual statement must conclude with an explicit citation tag (e.g., `[Source <chunk_id>]`). However, empirical production data from Foundational LLMs (GPT-4o, Claude 3.5 Sonnet) reveals that models will occasionally formulate a completely accurate, grounded sentence while inadvertently omitting the bracketed citation label.

A naive zero-hallucination gate treats any sentence without an explicit citation as an unsupported claim, either pruning the accurate sentence or lowering the Ragas Faithfulness score and alerting false ungroundedness.

## 2. Decision
We implement an **Implicit Provenance Recovery Fallback** (`ImplicitProvenanceService`) prior to NLI verification:
1. When a generated answer contains substantive sentences ($>10$ characters) lacking an explicit `[Source ...]` label, the service executes a word-overlap Jaccard similarity scan against all retrieved candidate chunks.
2. If the maximum Jaccard coefficient satisfies $\text{Jaccard}(S_{\text{claim}}, C_{\text{chunk}}) \ge 0.35$, the best-matching chunk is automatically bound to the claim.
3. The claim is flagged with `match_method = "implicit_jaccard"` and passed to the formal NLI Entailment Gate to verify premise entailment and calculate exact character offsets (`char_start`, `char_end`).

## 3. Consequences

### Positive:
* Eliminates false ungroundedness rejections on accurate, source-supported answers.
* Recovers 100% citation coverage and enables split-screen PDF bounding box overlays even when foundational models drop syntax labels.
* Maintains zero hallucinations: the claim must still pass the formal NLI entailment verifier (`Entailed`) before the citation is rendered.

### Negative / Trade-offs:
* Adds a sub-5ms in-memory string tokenization and set intersection overhead per un-annotated claim.
