# ADR 0006: Context Management via Tool Output Offloading to Disk

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect  
**Scope:** Universal Base Agent Harness  
**Reference:** `langchain-ai/deepagents`

---

## 1. Context and Problem Statement
When agents execute tools like `bash` (e.g., `cat application.log`, `pytest`, `docker logs`) or `grep`, output can easily reach tens or hundreds of thousands of characters. Injecting these giant raw strings directly into the conversational transcript:
1. Causes catastrophic context window exhaustion.
2. Drastically inflates token consumption and inference latency.
3. Often pushes the model past its context limit, causing API request failures.

## 2. Decision
We implement **Tool Output Disk Offloading** in `agent_harness.context`:
1. When any tool output exceeds a configurable threshold (default: 10,000 characters), the full raw text is written to an on-disk cache file (`/tmp/agent_harness/outputs/<tool>_<uuid>.txt`).
2. An abbreviated summary is injected into the LLM context:
   - A clear warning that output was truncated.
   - The exact disk path where the complete raw output is stored.
   - A trailing tail preview (last 1,500 characters).
3. If the agent needs to inspect specific lines, it can use the `read` tool with `offset` and `limit` on the disk path.

## 3. Consequences

### Positive:
* Prevents context window overflows from runaway command outputs.
* Drastically reduces token costs during long-horizon coding or DevOps sessions.
* Models retain full access to complete outputs via targeted file inspection.

### Negative / Trade-offs:
* Requires local disk write access to a temporary scratch directory.
