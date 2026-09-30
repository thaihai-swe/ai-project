# ADR 0004: Implement Formal NLI Entailment Gate for Zero-Hallucination

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect, Security & Compliance Lead  
**Consulted:** Core AI Team  
**Informed:** All Engineers  

---

## 1. Context and Problem Statement
Mainstream commercial RAG applications (including Google NotebookLM and ChatGPT Enterprise) rely exclusively on **prompt-based instructions** (*"Only answer based on the provided sources; do not extrapolate"*) to prevent hallucinations.

In empirical enterprise testing, system prompt instructions consistently fail under edge conditions:
* When sources omit critical numbers, the foundational LLM silently substitutes pre-trained parametric memory.
* When sources contain complex legal or clinical caveats, the LLM overgeneralizes or drops critical conditions.
* The application has no objective mechanism to verify whether a streamed sentence is factually true with respect to the source.

We evaluated:
1. **Prompt-Only Grounding**: Relying on system prompt guardrails.
2. **LLM-as-a-Judge Post-Check**: Re-prompting an LLM to evaluate the entire answer as a single block.
3. **Formal NLI (Natural Language Inference) Entailment Gate**: Decomposing answers into atomic factual claims and evaluating each claim against retrieved passages using a 3-way NLI entailment classifier.

## 2. Decision
We will implement an **Atomic Claim Decomposition & Formal NLI Entailment Gate** to verify all generated answers before finalizing turns and emitting trust badges.

### Rationale:
* **Mathematical Verifiability**: Rather than asking an LLM for a subjective opinion on an entire paragraph, the system extracts discrete, single-claim factual statements (*"Revenue grew 18% in Q2"*). Each claim is evaluated against source chunk text using a formal 3-way logic classifier:
  - `Entailed`: The claim is strictly logically necessitated by the text.
  - `Neutral`: The claim is unsupported by the text (pruned from answer).
  - `Contradiction`: The claim directly refutes the text (triggers regeneration).
* **Guarantees <0.5% Hallucination Rate**: This gate enforces our core SLA: only entailed claims receive citations and green trust badges.
* **Elimination of Phantom Citations**: When a claim is entailed, the system computes the exact verbatim substring match (`char_start`, `char_end`) within the supporting chunk. If no verbatim quote proves the claim, the citation badge is suppressed.

## 3. Consequences

### Positive:
* Prevents silent hallucinations and confabulations from reaching enterprise end-users.
* Generates an auditable claim-level provenance graph stored in `chat_turns.provenance_json`.
* Provides mathematical grounding scores ($0.0$ to $1.0$) for every turn.

### Negative / Trade-offs:
* Adds a verification step ($< 350$ms) after generation completes.
* Requires a high-throughput, low-latency NLI model or lightweight cross-encoder classifier.
