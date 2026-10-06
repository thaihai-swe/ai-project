"""Integration tests for the Filesystem Suite within ToolRegistry (AC-011)."""

from pathlib import Path

import pytest

from agent_harness.tools.base import BaseTool
from agent_harness.tools.filesystem.base_filesystem_tool import (
    BaseFilesystemTool,
)
from agent_harness.tools.filesystem.edit import EditTool
from agent_harness.tools.filesystem.glob import GlobTool
from agent_harness.tools.filesystem.grep import GrepTool
from agent_harness.tools.filesystem.read import ReadTool
from agent_harness.tools.filesystem.write import WriteTool
from agent_harness.tools.registry import ToolRegistry


def test_filesystem_tools_inheritance_and_schemas() -> None:
    """AC-011: Verify tools inherit from BaseTool and declare correct mutation flags."""
    tools = [
        (ReadTool(), False),
        (GlobTool(), False),
        (GrepTool(), False),
        (WriteTool(), True),
        (EditTool(), True),
    ]

    for tool, expected_mutating in tools:
        assert isinstance(tool, BaseFilesystemTool)
        assert isinstance(tool, BaseTool)
        assert tool.is_mutating is expected_mutating

        schema = tool.get_schema()
        assert schema["type"] == "function"
        assert "name" in schema["function"]
        assert "description" in schema["function"]
        assert "parameters" in schema["function"]
        assert schema["function"]["parameters"]["type"] == "object"


@pytest.mark.asyncio
async def test_registry_concurrency(tmp_path: Path) -> None:
    """AC-011: Verify ToolRegistry executes read-only tools concurrently and mutators cleanly."""
    file_a = tmp_path / "a.txt"
    file_b = tmp_path / "b.txt"
    file_a.write_text("content alpha\n", encoding="utf-8")
    file_b.write_text("content beta\n", encoding="utf-8")

    registry = ToolRegistry()
    registry.register(ReadTool(workspace_root=tmp_path))
    registry.register(GlobTool(workspace_root=tmp_path))
    registry.register(GrepTool(workspace_root=tmp_path))
    registry.register(WriteTool(workspace_root=tmp_path))
    registry.register(EditTool(workspace_root=tmp_path))

    # Phase 1: Parallel read-only batch
    read_calls = [
        {"id": "call_read_1", "name": "read", "arguments": {"file_path": "a.txt"}},
        {"id": "call_read_2", "name": "read", "arguments": {"file_path": "b.txt"}},
        {"id": "call_glob_1", "name": "glob", "arguments": {"pattern": "*.txt"}},
    ]

    results = await registry.execute_calls(read_calls)
    assert len(results) == 3

    res_map = {r.tool_call_id: r for r in results}
    assert "1: content alpha" in res_map["call_read_1"].result
    assert "1: content beta" in res_map["call_read_2"].result
    assert "a.txt" in res_map["call_glob_1"].result
    assert "b.txt" in res_map["call_glob_1"].result

    # Phase 2: Sequential write and edit batch
    mutation_calls = [
        {
            "id": "call_write_1",
            "name": "write",
            "arguments": {"file_path": "c.txt", "content": "hello world\n"},
        },
        {
            "id": "call_edit_1",
            "name": "edit",
            "arguments": {
                "file_path": "c.txt",
                "old_string": "world",
                "new_string": "agent",
            },
        },
    ]

    mut_results = await registry.execute_calls(mutation_calls)
    assert len(mut_results) == 2
    assert not mut_results[0].is_error
    assert not mut_results[1].is_error

    # Verify final disk content
    c_content = (tmp_path / "c.txt").read_text(encoding="utf-8")
    assert c_content == "hello agent\n"


@pytest.mark.asyncio
async def test_end_to_end_filesystem_lifecycle(tmp_path: Path) -> None:
    """AC-011: Test full lifecycle across write, read, glob, grep, and edit tools."""
    write_tool = WriteTool(workspace_root=tmp_path)
    read_tool = ReadTool(workspace_root=tmp_path)
    glob_tool = GlobTool(workspace_root=tmp_path)
    grep_tool = GrepTool(workspace_root=tmp_path)
    edit_tool = EditTool(workspace_root=tmp_path)

    # 1. Write file
    w_res = await write_tool.execute(
        file_path="src/service.py",
        content="def run_task():\n    return 'initial'\n",
    )
    assert not w_res.is_error

    # 2. Read file
    r_res = await read_tool.execute(file_path="src/service.py")
    assert "1: def run_task():" in r_res.result

    # 3. Glob files
    g_res = await glob_tool.execute(pattern="**/*.py")
    assert "src/service.py" in g_res.result

    # 4. Grep file content
    grep_res = await grep_tool.execute(pattern=r"def run_task")
    assert "src/service.py:1:def run_task():" in grep_res.result

    # 5. Edit file
    e_res = await edit_tool.execute(
        file_path="src/service.py",
        old_string="'initial'",
        new_string="'updated'",
    )
    assert not e_res.is_error

    # 6. Verify modified file
    r2_res = await read_tool.execute(file_path="src/service.py")
    assert "2:     return 'updated'" in r2_res.result
