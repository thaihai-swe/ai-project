# ADR 0002: Use Pydantic v2 and Automated JSON Schema for Tool Contracts

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect  
**Scope:** Universal Base Agent Harness  

---

## 1. Context and Problem Statement
Tools executed by agents receive raw JSON arguments from LLMs. Without strict, type-safe validation:
* Malformed tool arguments cause runtime crashes.
* Models lack strict JSON schemas specifying required fields, types, and parameter descriptions.

## 2. Decision
Every tool in the harness must define its parameters as a Pydantic v2 `BaseModel`:
1. Tool parameters are automatically validated at runtime via Rust-backed `pydantic-core`.
2. The tool's JSON schema is dynamically exported (`model_json_schema()`) and sent to OpenAI / Anthropic function-calling endpoints.
3. If an LLM provides invalid arguments, Pydantic's structured validation error is formatted and returned to the LLM as a tool error, enabling the model to self-correct on the subsequent turn.

## 3. Consequences

### Positive:
* Type safety and compile-time inspection for all tools.
* Automatic, accurate tool schemas delivered to LLMs without manual JSON writing.
* High-speed validation throughput.
