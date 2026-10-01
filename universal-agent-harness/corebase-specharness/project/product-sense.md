# Product Sense

> Ownership: `Adopter-owned`  
> Sourced from `docs/UNIVERSAL_AGENT_HARNESS_PRD.md`

## Product Vision

A high-performance, model-agnostic, and secure in-process execution harness for autonomous AI agents, providing OS-level tool sandboxing, two-tier dynamic tool loading, and sub-millisecond coroutine loops.

## Problem Statement

Foundational LLMs provide reasoning capabilities, but framework bloat (LangChain, AutoGen, CrewAI) introduces abstraction hell, brittle prompt-based security, and a massive static tool schema tax (wasting 14,000+ input tokens per turn). Production agents require an in-process, OS-fenced execution engine with prompt caching alignment and offline testability.

## Target Users & Personas

| Persona | Role | Primary Goal | Key Pain Point |
| - | - | - | - |
| Agent Framework Engineer | Core SDK Developer | Build reliable, fast, and secure downstream agents | Framework overhead, obscure call stacks, broken streaming |
| Enterprise Coding Agent Team | Product Engineer | Automated codebase refactoring, diff editing, and bash execution | Accidental directory escapes, runaway processes, tool confusion |
| Enterprise RAG Platform Team | AI/ML Engineer | Grounded document intelligence with custom tool pipelines | Complex custom tool integration and token budget exhaustion |

## Success Metrics

| Metric | Current | Target | Measurement Method |
| - | - | - | - |
| Baseline Tool Overhead | ~14,000 tokens (static) | ~1,500 tokens (two-tier) | Automated token measurement |
| Prompt Cache Discount | 0% | $\ge 90\%$ | Anthropic cache hit telemetry |
| Loop Latency Overhead | Multi-ms | $< 5.0\text{ ms}$ | Automated CI benchmark |
| Subprocess Kill SLA | Unbounded | $< 50\text{ ms}$ | Timeout signal test |

## Domain Context & Business Rules

- **Execution Boundary Invariant**: The LLM reasoning output must always be intercepted and validated through OS-level sandbox fencing (`HostSubprocessSandbox`) and path canonicalization before disk mutation.
- **Progressive Tool Loadout**: Start every session with only Tier-1 primitives (~1,500 tokens). Specialized tools (Git, DB, MCP) reside in `ToolCatalog` and must be dynamically mounted via `skill` or `tool_search`.
- **Cache Breakpoint Stability**: Prompts must maintain a strict Static-Head (immutable guidelines) and Dynamic-Tail (active tools and history) boundary separated by an ephemeral cache breakpoint.

## Product Principles

1. **Zero Framework Bloat**: Pure Python 3.11+ coroutines and Pydantic v2.
2. **Tool-Level Fencing**: Security enforced at the OS/process boundary (`os.setsid`, realpath), not by prompting.
3. **Two-Tier Progressive Disclosure**: Start with 8 primitives; mount specialized tools on demand.
4. **$0-Cost Deterministic Testing**: 100% offline testability via `MockLLMProvider`.
