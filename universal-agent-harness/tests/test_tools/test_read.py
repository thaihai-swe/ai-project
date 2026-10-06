"""Unit tests for ReadTool and ReadParams."""

from pathlib import Path

import pytest

from agent_harness.tools.filesystem.read import ReadTool


@pytest.mark.asyncio
async def test_read_tool_basic_pagination(tmp_path: Path) -> None:
    """Verify 1-indexed line formatting and limit handling."""
    test_file = tmp_path / "sample.txt"
    test_file.write_text("line one\nline two\nline three\nline four\n", encoding="utf-8")

    tool = ReadTool(workspace_root=tmp_path)
    res = await tool.execute(file_path="sample.txt", offset=2, limit=2)

    assert not res.is_error
    assert res.result == "2: line two\n3: line three"


@pytest.mark.asyncio
async def test_read_tool_default_parameters(tmp_path: Path) -> None:
    """Verify default offset=1 and default limit."""
    test_file = tmp_path / "sample.txt"
    test_file.write_text("alpha\nbeta\n", encoding="utf-8")

    tool = ReadTool(workspace_root=tmp_path)
    res = await tool.execute(file_path="sample.txt")

    assert not res.is_error
    assert res.result == "1: alpha\n2: beta"


@pytest.mark.asyncio
async def test_read_tool_empty_file(tmp_path: Path) -> None:
    """Verify reading empty file returns empty string."""
    test_file = tmp_path / "empty.txt"
    test_file.write_text("", encoding="utf-8")

    tool = ReadTool(workspace_root=tmp_path)
    res = await tool.execute(file_path="empty.txt")

    assert not res.is_error
    assert res.result == ""


@pytest.mark.asyncio
async def test_read_tool_offset_beyond_eof(tmp_path: Path) -> None:
    """Verify offset greater than total lines produces clear message."""
    test_file = tmp_path / "short.txt"
    test_file.write_text("single line\n", encoding="utf-8")

    tool = ReadTool(workspace_root=tmp_path)
    res = await tool.execute(file_path="short.txt", offset=5)

    assert not res.is_error
    assert "Offset 5 is beyond end of file (1 lines)" in res.result


@pytest.mark.asyncio
async def test_read_tool_non_existent_file(tmp_path: Path) -> None:
    """Verify non-existent file returns error ToolResult."""
    tool = ReadTool(workspace_root=tmp_path)
    res = await tool.execute(file_path="missing.txt")

    assert res.is_error
    assert "File not found" in res.result


@pytest.mark.asyncio
async def test_read_tool_directory_target(tmp_path: Path) -> None:
    """Verify directory target returns error ToolResult."""
    sub_dir = tmp_path / "sub"
    sub_dir.mkdir()

    tool = ReadTool(workspace_root=tmp_path)
    res = await tool.execute(file_path="sub")

    assert res.is_error
    assert "Cannot read directory" in res.result


@pytest.mark.asyncio
async def test_read_tool_binary_file_protection(tmp_path: Path) -> None:
    """Verify reading a binary file returns error ToolResult."""
    bin_file = tmp_path / "binary.bin"
    bin_file.write_bytes(b"\x00\x01\x02\xff\xfe")

    tool = ReadTool(workspace_root=tmp_path)
    res = await tool.execute(file_path="binary.bin")

    assert res.is_error
    assert "Cannot read binary file" in res.result


@pytest.mark.asyncio
async def test_read_tool_workspace_root_confinement(tmp_path: Path) -> None:
    """Verify traversal outside workspace root is blocked."""
    outside_file = tmp_path.parent / "outside.txt"
    outside_file.write_text("secret", encoding="utf-8")

    tool = ReadTool(workspace_root=tmp_path)
    res = await tool.execute(file_path="../outside.txt")

    assert res.is_error
    assert "Access denied" in res.result


def test_read_tool_schema_and_metadata() -> None:
    """Verify tool metadata and schema generation."""
    tool = ReadTool()
    assert tool.name == "read"
    assert not tool.is_mutating
    schema = tool.get_schema()
    assert schema["function"]["name"] == "read"
    assert "file_path" in schema["function"]["parameters"]["properties"]
