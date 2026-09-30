# ADR 0000: Use Architecture Decision Records (ADRs)

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect  
**Scope:** Universal Base Agent Harness  

---

## 1. Context and Problem Statement
The Universal Base Agent Harness provides foundational runtime infrastructure for high-stakes autonomous agents (Coding Agents, RAG platforms, DevOps automation). Significant architectural and security decisions (sandboxing boundaries, permission models, event lifecycle) must be documented transparently to preserve rationale and prevent architectural regression.

## 2. Decision
We will use lightweight Architecture Decision Records (ADRs) formatted in Markdown, stored in `docs/adr/`, and registered in `docs/adr/index.md`.

## 3. Consequences
* All technical trade-offs are explicitly recorded with Context, Decision, and Consequences.
* Downstream consumer projects (Coding Agent, RAG platform) understand the guarantees and contracts provided by the harness.
