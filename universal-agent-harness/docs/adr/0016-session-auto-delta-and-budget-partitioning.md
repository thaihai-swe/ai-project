# ADR 0016: SHA-256 Session Auto-Delta & Must/Should Budget Partitioning

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect  
**Scope:** Universal Base Agent Harness  
**References:** `thaihai-swe/open-coding-agent` (`CoreBase-SpecHarness`), Anthropic Context Compaction

---

## 1. Context and Problem Statement
In multi-turn autonomous coding and RAG workflows:
* **Context Duplication Tax**: Agents frequently reload reference documents, specifications, or file contents into subsequent turns of the same uncompacted session. Re-injecting unchanged 5,000-token specifications across 10 turns costs 50,000 redundant tokens.
* **Token Budget Starvation**: When token budgets are tight, naive truncators arbitrarily cut off the bottom of the prompt, often lopping off critical safety rules, active tool definitions, or the user's primary prompt.

## 2. Decision

### Part 1: SHA-256 Session Auto-Delta Fingerprinting
The harness context compiler tracks SHA-256 hashes of all injected files and Markdown H2 (`## `) sections in the active session metadata:
```json
{
  "last_context_fingerprint": "a3f5b7...",
  "injected_slices": {
    "spec.md#requirements": "9e2c41...",
    "schema.sql": "11b0fa..."
  }
}
```
1. During turn preparation (`prepare_request`), if a file or section has *not changed* since its prior injection in the current uncompacted session, it is omitted from the new prompt payload.
2. If the user explicitly asks to reload (`--full`) or if the session has been compacted, the fingerprint cache resets and all active sources are re-injected.

### Part 2: Must vs Should Token Budget Partitioning
Context channels are strictly divided into priority tiers:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        TOKEN BUDGET ALLOCATION HIERARCHY               │
├────────────────────────────────────────────────────────────────────────┤
│ MUST CHANNELS (Non-negotiable; always retained regardless of budget)   │
│  • Core Safety Policies (`AGENTS.md`)                                  │
│  • Active Tier-1 & Tier-2 Tool JSON Schemas                            │
│  • Current User Prompt & Immediate Task Instructions                   │
│  • Most Recent Turn Tool Results                                       │
├────────────────────────────────────────────────────────────────────────┤
│ SHOULD CHANNELS (Elastic; trimmed or omitted when budget is exceeded)   │
│  • Background Domain Glossary & Architectural Guidelines               │
│  • Bounded Codebase Excerpts & Search Results                          │
│  • Historical Turns (Compacted via Sliding-Window Summarization)       │
│  • Durable Memory Heuristics                                           │
└────────────────────────────────────────────────────────────────────────┘
```
If total tokens approach the budget limit:
1. `Should` channels are progressively trimmed or omitted in reverse-priority order.
2. `Must` channels are never dropped. If `Must` channels alone exceed the budget, an explicit `TokenOverrunWarning` is emitted to the event stream.

## 3. Consequences
### Positive:
* Saves an additional 40%–60% of redundant context tokens across multi-turn sessions.
* Guarantees that critical safety policies and tool definitions are never truncated out of existence.
* Maximizes the prompt cache hit rate by keeping Static-Head sections untouched.
