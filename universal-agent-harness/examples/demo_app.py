"""Runnable console demo demonstrating Feature Groups 1, 2, and 4.

- Feature Group 1: In-process async Agent loop, dual-message DAG, typed event stream.
- Feature Group 2: Two-tier progressive disclosure (ToolCatalog -> ToolRegistry),
  tool_search discovery, JSONRepairEngine auto-healing, and ToolDiffer schema tracking.
- Feature Group 4: Atomic Filesystem Suite (ReadTool, WriteTool, EditTool, GlobTool, GrepTool)
  with atomic swap files, exact-match refactoring, dual-engine regex search,
  VCS/.agentignore noise suppression, and concurrent execution barriers.
"""

from __future__ import annotations

import asyncio
import shutil
from pathlib import Path

from agent_harness.engine.events import (
    AgentEndEvent,
    AgentStartEvent,
    MessageEndEvent,
    TokenEvent,
    ToolEndEvent,
    ToolPreflightEvent,
    TurnEndEvent,
    TurnStartEvent,
)
from agent_harness.engine.loop import Agent
from agent_harness.providers.mock import MockLLMProvider
from agent_harness.tools import (
    EditTool,
    GlobTool,
    GrepTool,
    ReadTool,
    ToolCatalog,
    ToolDiffer,
    ToolRegistry,
    ToolSearchTool,
    WriteTool,
)


def setup_demo_workspace(workspace_dir: Path) -> None:
    """Prepare a realistic filesystem workspace with code and noise directories."""
    if workspace_dir.exists():
        shutil.rmtree(workspace_dir)
    workspace_dir.mkdir(parents=True, exist_ok=True)

    # Legitimate directory
    (workspace_dir / "src").mkdir(parents=True, exist_ok=True)

    # Noise directories that should be automatically suppressed by Glob and Grep
    (workspace_dir / ".git").mkdir()
    (workspace_dir / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    (workspace_dir / "node_modules" / "express").mkdir(parents=True)
    (workspace_dir / "node_modules" / "express" / "index.js").write_text(
        "console.log('ignored');\n", encoding="utf-8"
    )

    # Custom harness ignore file
    (workspace_dir / ".agent-harness").mkdir()
    (workspace_dir / ".agent-harness" / ".agentignore").write_text(
        "*.cache\ntmp/\n", encoding="utf-8"
    )
    (workspace_dir / "app.cache").write_text("temporary data\n", encoding="utf-8")


async def main() -> None:
    print("=" * 75)
    print("UNIVERSAL AGENT HARNESS — CONSOLE DEMO (FEATURE GROUPS 1, 2, & 4)")
    print("=" * 75)

    workspace_dir = Path(".agent-harness/demo_workspace").resolve()
    setup_demo_workspace(workspace_dir)

    # Setup Tool Catalog (Tier 2 deferred storage) and Registry (Tier 1 active)
    catalog = ToolCatalog()
    registry = ToolRegistry()

    # Register Tier-1 read-only filesystem tools in registry (safe baseline)
    read_tool = ReadTool(workspace_root=workspace_dir)
    glob_tool = GlobTool(workspace_root=workspace_dir)
    grep_tool = GrepTool(workspace_root=workspace_dir)

    registry.register(read_tool)
    registry.register(glob_tool)
    registry.register(grep_tool)

    # Register Tier-2 mutating filesystem tools in catalog (deferred until needed)
    write_tool = WriteTool(workspace_root=workspace_dir)
    edit_tool = EditTool(workspace_root=workspace_dir)

    catalog.register(write_tool)
    catalog.register(edit_tool)

    # Add tool_search meta-tool to registry so the agent can discover deferred tools
    search_meta_tool = ToolSearchTool(catalog=catalog, registry=registry)
    registry.register(search_meta_tool)

    print("\n[1] Initial Tool Loadout (Tier-1 Core Baseline):")
    for t in registry.list_tools():
        mut_flag = "[mutating]" if t.is_mutating else "[read-only]"
        print(f"  • {t.name:15} {mut_flag:12} : {t.description}")
    print(f"  Catalog deferred tools: {[t.name for t in catalog.list_tools()]}")

    differ = ToolDiffer()
    baseline_schemas = registry.list_schemas()

    # Configure Mock LLM Provider simulating a multi-turn developer workflow
    mock_provider = MockLLMProvider(delay_per_token=0.01)

    # Turn 0: LLM discovers the mutating "write" tool using tool_search
    # Simulates JSON healing with markdown fence and unquoted keys
    mock_provider.enqueue_tool_call(
        tool_call_id="call_search_write",
        name="tool_search",
        arguments='```json\n{query: "write file", limit: 1,}\n```',
    )

    # Turn 1: LLM creates src/service.py using newly mounted write tool
    mock_provider.enqueue_tool_call(
        tool_call_id="call_write_1",
        name="write",
        arguments=(
            '{"file_path": "src/service.py", "content": '
            '"def calculate_tax(subtotal):\\n    return subtotal * 0.05\\n"}'
        ),
    )

    # Turn 2: LLM inspects the created file using 1-indexed pagination with read tool
    mock_provider.enqueue_tool_call(
        tool_call_id="call_read_1",
        name="read",
        arguments='{"file_path": "src/service.py", "offset": 1, "limit": 10}',
    )

    # Turn 3: LLM discovers the mutating "edit" tool using tool_search
    mock_provider.enqueue_tool_call(
        tool_call_id="call_search_edit",
        name="tool_search",
        arguments='{"query": "edit file replacement"}',
    )

    # Turn 4: LLM surgically updates tax rate using exact-match edit tool
    mock_provider.enqueue_tool_call(
        tool_call_id="call_edit_1",
        name="edit",
        arguments=(
            '{"file_path": "src/service.py", '
            '"old_string": "0.05", "new_string": "0.08"}'
        ),
    )

    # Turn 5: LLM searches across code using dual-engine grep tool
    mock_provider.enqueue_tool_call(
        tool_call_id="call_grep_1",
        name="grep",
        arguments='{"pattern": "def calculate_tax", "include": "*.py"}',
    )

    # Turn 6: LLM traverses workspace using glob tool (verifying noise pruning)
    mock_provider.enqueue_tool_call(
        tool_call_id="call_glob_1",
        name="glob",
        arguments='{"pattern": "**/*"}',
    )

    # Turn 7: LLM provides final answer text stream
    mock_provider.enqueue_token_stream(
        [
            "Successfully created and refactored ",
            "src/service.py to an 8% tax rate. ",
            "Verified all files via glob and grep.",
        ],
        finish_reason="stop",
    )

    session_dir = Path(".agent-harness/sessions")
    agent = Agent(
        provider=mock_provider,
        tools=registry,
        system_prompt="You are a software engineering assistant.",
        session_dir=session_dir,
    )

    print("\n[2] Executing Agent Loop with Real-Time Event Stream:")
    print("-" * 75)

    async for event in agent.prompt("Create service.py, update tax rate, and verify files"):
        if isinstance(event, AgentStartEvent):
            print(f"  ▶ [AgentStart] Model: {event.model} | Active Tools: {event.tools_declared}")
        elif isinstance(event, TurnStartEvent):
            print(f"\n  ── Turn {event.turn_index} Start ──")
        elif isinstance(event, ToolPreflightEvent):
            print(f"  ⚙ [ToolPreflight] Call ID: {event.tool_call_id} | Name: {event.tool_name}")
        elif isinstance(event, ToolEndEvent):
            # Indent multi-line tool outputs for clean console display
            indented = "\n    ".join(event.result.strip().splitlines())
            print(f"  ✔ [ToolEnd] Result:\n    {indented}")
        elif isinstance(event, TokenEvent):
            print(event.delta, end="", flush=True)
        elif isinstance(event, MessageEndEvent):
            print(f"\n  ■ [MessageEnd] Finish reason: {event.finish_reason}")
        elif isinstance(event, TurnEndEvent):
            print(f"  ── Turn {event.turn_index} End ──")
        elif isinstance(event, AgentEndEvent):
            print(f"\n  ⏹ [AgentEnd] Final status: {event.final_status}")

    print("-" * 75)

    # Detect schema changes between baseline and current turn
    active_schemas = registry.list_schemas()
    diff = differ.diff(baseline_schemas, active_schemas)
    print("\n[3] Turn-Level Schema Diffing (ToolDiffer):")
    print(f"  Added tools   : {diff.added}")
    print(f"  Removed tools : {diff.removed}")
    print(f"  Unchanged     : {diff.unchanged}")
    print(f"  Has changes   : {diff.has_changes}")

    # Evict Tier-2 tools back to baseline
    evicted = registry.evict_tier2()
    print("\n[4] Tier-2 Eviction (evict_tier2):")
    print(f"  Evicted tools : {evicted}")
    print(f"  Remaining     : {[t.name for t in registry.list_tools()]}")

    diff_after = differ.diff(baseline_schemas, registry.list_schemas())
    print(f"  Reverted to baseline: {not diff_after.has_changes}")

    # Inspect persisted session artifact
    session_file = session_dir / f"{agent.session_id}.json"
    print("\n[5] Session Persistence (JsonSessionStore):")
    print(f"  Session ID    : {agent.session_id}")
    print(f"  Persisted file: {session_file} (exists: {session_file.exists()})")

    # Clean up demo workspace
    if workspace_dir.exists():
        shutil.rmtree(workspace_dir)

    print("\n" + "=" * 75)
    print("DEMO COMPLETE")
    print("=" * 75)


if __name__ == "__main__":
    asyncio.run(main())
