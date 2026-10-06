"""Unit tests for WriteTool and WriteParams."""

from pathlib import Path
from unittest.mock import patch

import pytest

from agent_harness.tools.filesystem.write import WriteTool


@pytest.mark.asyncio
async def test_write_tool_creates_new_file(tmp_path: Path) -> None:
    """Verify writing a new file creates it with correct content."""
    tool = WriteTool(workspace_root=tmp_path)
    res = await tool.execute(file_path="hello.txt", content="Hello, World!\n")

    assert not res.is_error
    assert res.is_mutating
    target = tmp_path / "hello.txt"
    assert target.exists()
    assert target.read_text(encoding="utf-8") == "Hello, World!\n"


@pytest.mark.asyncio
async def test_write_tool_creates_nested_directories(tmp_path: Path) -> None:
    """Verify auto-creation of missing parent directories."""
    tool = WriteTool(workspace_root=tmp_path)
    res = await tool.execute(
        file_path="sub/nested/dir/target.py",
        content="print('ok')\n",
    )

    assert not res.is_error
    target = tmp_path / "sub" / "nested" / "dir" / "target.py"
    assert target.exists()
    assert target.read_text(encoding="utf-8") == "print('ok')\n"


@pytest.mark.asyncio
async def test_write_tool_overwrites_existing_file(tmp_path: Path) -> None:
    """Verify overwriting an existing file replaces content cleanly."""
    target = tmp_path / "data.json"
    target.write_text('{"initial": 1}', encoding="utf-8")

    tool = WriteTool(workspace_root=tmp_path)
    res = await tool.execute(file_path="data.json", content='{"updated": 2}')

    assert not res.is_error
    assert target.read_text(encoding="utf-8") == '{"updated": 2}'


@pytest.mark.asyncio
async def test_write_tool_workspace_root_confinement(tmp_path: Path) -> None:
    """Verify escaping workspace root is rejected."""
    tool = WriteTool(workspace_root=tmp_path)
    res = await tool.execute(file_path="../outside.txt", content="denied")

    assert res.is_error
    assert "Access denied" in res.result


@pytest.mark.asyncio
async def test_write_tool_cannot_write_to_directory(tmp_path: Path) -> None:
    """Verify writing to an existing directory path returns an error."""
    existing_dir = tmp_path / "my_dir"
    existing_dir.mkdir()

    tool = WriteTool(workspace_root=tmp_path)
    res = await tool.execute(file_path="my_dir", content="invalid")

    assert res.is_error
    assert "Cannot write to directory" in res.result


@pytest.mark.asyncio
async def test_write_tool_failure_isolation_preserves_original(tmp_path: Path) -> None:
    """Verify failure during atomic replace preserves original and removes swap file."""
    target = tmp_path / "critical.txt"
    target.write_text("pristine content", encoding="utf-8")

    tool = WriteTool(workspace_root=tmp_path)

    with patch("os.replace", side_effect=OSError("Disk write error")):
        res = await tool.execute(file_path="critical.txt", content="corrupted data")

    assert res.is_error
    assert "Failed to write file" in res.result
    # Original file must remain unchanged
    assert target.read_text(encoding="utf-8") == "pristine content"
    # No orphan swap files should remain
    swap_files = list(tmp_path.glob(".tmp.*"))
    assert len(swap_files) == 0


def test_write_tool_metadata_and_schema() -> None:
    """Verify WriteTool metadata and schema structure."""
    tool = WriteTool()
    assert tool.name == "write"
    assert tool.is_mutating
    schema = tool.get_schema()
    assert schema["function"]["name"] == "write"
    assert "content" in schema["function"]["parameters"]["properties"]
