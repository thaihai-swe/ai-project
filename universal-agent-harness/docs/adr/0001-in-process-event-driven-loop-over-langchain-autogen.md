# ADR 0001: Adopt In-Process Event-Driven Loop Over LangChain/AutoGen

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect  
**Scope:** Universal Base Agent Harness  

---

## 1. Context and Problem Statement
We evaluated third-party agent orchestration frameworks (LangChain, AutoGen, CrewAI) versus building a tailored, in-process event-driven loop in Python.
Heavy frameworks introduce:
1. Excessive dependency trees and version conflicts.
2. Opaque abstractions hiding the actual LLM tool-calling cycle.
3. High latency and complex debugging when mid-flight steering or aborting is required.

## 2. Decision
We will build a clean, in-process asynchronous agent loop (~400 lines of type-safe Python 3.11+) directly orchestrating LLM streaming, tool dispatch, steering queues, and cancellation.

## 3. Consequences

### Positive:
* Sub-millisecond execution overhead between model completion and tool invocation.
* 100% architectural transparency: every coroutine and state transition is directly observable.
* Native mid-flight steering (`agent.steer()`) and immediate cancellation (`agent.abort()`).
* Zero external framework lock-in.

### Negative / Trade-offs:
* Requires maintaining the core loop and provider serialization internally.
