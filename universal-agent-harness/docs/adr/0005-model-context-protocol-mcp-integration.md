# ADR 0005: Integrate Anthropic Model Context Protocol (MCP)

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect  
**Scope:** Universal Base Agent Harness  

---

## 1. Context and Problem Statement
To make the Universal Base Agent Harness truly universal and interoperable with external enterprise services (Postgres, GitHub, Slack, Brave Search, Figma), the harness requires an open, standardized protocol to dynamically connect to external tool providers.

## 2. Decision
We implement a native **Model Context Protocol (MCP)** client inside `agent_harness.mcp`:
1. Supports `stdio` transport (managing local subprocess MCP servers) and `sse` transport (connecting to remote MCP servers).
2. Dynamically queries MCP server capabilities (`tools/list`, `resources/list`) during startup.
3. Automatically maps MCP tool schemas into `BaseTool` instances registered in the agent's tool loadout.

## 3. Consequences

### Positive:
* Instant compatibility with the entire open-source MCP ecosystem (hundreds of pre-built tools).
* Enables specialized agents (Coding, RAG, DevOps) to connect to arbitrary databases and APIs without custom Python wrapper code.
