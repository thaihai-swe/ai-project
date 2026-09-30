# ADR 0018: Interactive Approval Broker and Provider Wire Protocol Adapters

**Status:** Accepted  
**Date:** 2025-09-30  
**Deciders:** Lead Architect  
**Scope:** Universal Base Agent Harness  
**References:** `@deepseek-ai/dsh` approval policy, OpenAI Chat Completions API, Anthropic Messages API Tool Use

---

## 1. Context and Problem Statement

When operating autonomous agents in production environments:
1. **Interactive Human-in-the-Loop Governance**: In `PermissionMode.DEFAULT`, state-mutating actions (`bash`, `write`, `edit`, `git_commit`) require human consent. In a pure asynchronous coroutine loop (`async for event in agent.prompt(...)`), halting execution synchronously or prompting via CLI `input()` freezes the event loop, breaks web server integrations (FastAPI/SSE), and makes headless UI embedding impossible.
2. **Provider Wire Protocol Impedance**: Different LLM providers format conversational history, tool declarations, and tool results incompatibly:
   * **OpenAI**: Emits `assistant` messages with an array of `tool_calls`. Tool results are returned as independent messages with `role: "tool"` and `tool_call_id: "..."`.
   * **Anthropic**: Emits `assistant` messages containing `tool_use` content blocks. Crucially, Anthropic requires tool results to be returned as `tool_result` content blocks nested inside a `user` role message.
   * **Ollama / Local Models**: Frequently require OpenAI-compatible wire formats or raw prompt templates.

Coupling the internal stateful agent loop to any one vendor's wire schema compromises model portability and pollutes internal session logs with vendor-specific wire artifacts.

---

## 2. Decision

### Part 1: Asynchronous Future-Based ApprovalBroker
We implement an in-process, non-blocking approval broker:
1. When `PermissionChecker` detects that a tool requires confirmation (under `PermissionMode.DEFAULT` for mutating operations), it yields a `tool_preflight` event with `requires_approval: True` and creates an `asyncio.Future[ApprovalDecision]` keyed by `tool_call_id`.
2. The agent coroutine loop awaits the future asynchronously without blocking other non-conflicting tasks.
3. The upstream caller (CLI prompt, WebSocket handler, or Web UI) resolves the approval by calling:
   ```python
   await agent.resolve_approval(tool_call_id, approved=True, justification="Approved by admin")
   ```
4. If approved, execution proceeds to the tool engine; if rejected, a `ToolResult(is_error=True, output="Tool execution rejected by user.")` is appended and returned to the LLM.

### Part 2: Decoupled Provider Wire Protocol Adapters
We introduce an explicit `BaseWireAdapter` interface:
```python
class BaseWireAdapter(ABC):
    @abstractmethod
    def format_messages(self, messages: List[AgentMessage], system_prompt: str) -> Any: ...
```
1. **`OpenAIWireAdapter`**: Translates `AgentMessage` to standard `{"role": "tool", "tool_call_id": id}` messages.
2. **`AnthropicWireAdapter`**: Translates `AgentMessage` to Anthropic's `tool_result` blocks inside `{"role": "user", "content": [...]}`.
3. **Internal Purity**: The agent's internal message DAG (`AgentMessage`) and persistence stores (JSONL and SQLite) remain strictly vendor-agnostic. Wire translation occurs exclusively at the model dispatch boundary.

---

## 3. Consequences

### Positive:
* Enables non-blocking human-in-the-loop approvals across CLI, Web, and remote API callers without freezing coroutine loops.
* Completely isolates the agent's internal message model from third-party vendor schema churn.
* Allows seamless runtime hot-swapping between Anthropic Claude, OpenAI GPT-4o, and local Ollama models within the same session.

### Negative / Trade-offs:
* Requires callers in `PermissionMode.DEFAULT` to monitor the event stream and resolve approvals via `agent.resolve_approval()`. (Callers in `PermissionMode.AUTO` bypass this automatically).

---
*(Registry maintained in accordance with ADR 0000)*
