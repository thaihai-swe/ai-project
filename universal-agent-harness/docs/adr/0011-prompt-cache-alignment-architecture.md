# ADR 0011: Prompt-Cache Alignment Architecture (Static-Head / Dynamic-Tail)

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect  
**Scope:** Universal Base Agent Harness  
**References:** Anthropic Prompt Caching Guide, DeepSeek Prefix Caching, OpenAI Prompt Caching

---

## 1. Context and Problem Statement
Modern foundational LLM providers (Anthropic Claude 3.5, DeepSeek-V3, OpenAI GPT-4o) offer massive **Prompt Caching** discounts:
* Input tokens that match a cached prefix receive an **up to 90% cost discount** ($0.30 / M tokens vs $3.00 / M tokens).
* Time-to-First-Token (TTFT) latency decreases by **50%–80%** because cached tokens bypass transformer pre-fill computation.

However, prompt caching requires strict **byte-for-byte prefix stability**:
* If dynamic tools, variable timestamps, or active skills are injected into the *middle* or *head* of the prompt, the byte sequence diverges, completely breaking cache hits across consecutive conversational turns.

## 2. Decision
We mandate a **Static-Head / Dynamic-Tail Prompt Architecture** across all model provider serializations:

```
┌────────────────────────────────────────────────────────────────────────┐
│ STATIC-HEAD (100% Immutable Byte-for-Byte across all turns)            │
│  1. Core System Prompt Instructions & Guidelines                       │
│  2. Tier-1 Core Primitive Tool Schemas (bash, read, write, etc.)       │
│  3. [CACHE BREAKPOINT: cache_control = {"type": "ephemeral"}]          │
├────────────────────────────────────────────────────────────────────────┤
│ DYNAMIC-TAIL (Appended only at or after the cache breakpoint)          │
│  4. Tier-2 Deferred Tool Schemas (Mounted on-demand via skills/search) │
│  5. Active Skill Documentation (Injected via skill(name))              │
│  6. Multi-Turn Conversational History & Tool Results                   │
└────────────────────────────────────────────────────────────────────────┘
```

### Key Implementation Directives:
1. **Never Inject Timestamps in the Leading System Prompt**: Place dynamic execution timestamps in user messages or ephemeral tool contexts.
2. **Explicit Cache Breakpoints**: When communicating with Anthropic or compatible APIs, explicitly attach the `cache_control: {"type": "ephemeral"}` metadata marker to the final block of the Static-Head.
3. **Dynamic Elements Follow the Breakpoint**: Lazily mounted Tier-2 tools and skill guides are serialized immediately following the static breakpoint, preserving the upstream cache for all subsequent turns.

## 3. Consequences

### Positive:
* Guarantees 100% prompt cache hit rates on the baseline system instructions and Tier-1 tool schemas across all turns.
* Compounds with our Lazy Loading architecture: turns with only Tier-1 tools achieve up to **90% API cost reductions**.
* TTFT drops from ~800ms down to ~180ms on cached turns.

### Negative / Trade-offs:
* Requires strict ordering when constructing provider request payloads in `BaseLLMProvider`.
