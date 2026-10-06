"""Unit tests for EditTool and EditParams."""

from pathlib import Path

import pytest

from agent_harness.tools.filesystem.edit import EditTool


@pytest.mark.asyncio
async def test_edit_tool_unique_match_replacement(tmp_path: Path) -> None:
    """Verify unique substring replacement succeeds atomically."""
    test_file = tmp_path / "code.py"
    test_file.write_text("def hello():\n    return 'old'\n", encoding="utf-8")

    tool = EditTool(workspace_root=tmp_path)
    res = await tool.execute(
        file_path="code.py",
        old_string="return 'old'",
        new_string="return 'new'",
    )

    assert not res.is_error
    assert res.is_mutating
    assert "Successfully replaced 1 occurrence(s)" in res.result
    assert test_file.read_text(encoding="utf-8") == "def hello():\n    return 'new'\n"


@pytest.mark.asyncio
async def test_edit_tool_target_not_found(tmp_path: Path) -> None:
    """Verify missing target string returns error mentioning EditTargetNotFoundError."""
    test_file = tmp_path / "code.py"
    test_file.write_text("value = 1\n", encoding="utf-8")

    tool = EditTool(workspace_root=tmp_path)
    res = await tool.execute(
        file_path="code.py",
        old_string="nonexistent_string",
        new_string="replacement",
    )

    assert res.is_error
    assert res.is_mutating
    assert "Target string not found in 'code.py'" in res.result


@pytest.mark.asyncio
async def test_edit_tool_ambiguous_target_error(tmp_path: Path) -> None:
    """Verify multiple matches without replace_all=True returns error mentioning AmbiguousEditTargetError."""
    test_file = tmp_path / "code.py"
    test_file.write_text("counter = 0\ncounter = 0\n", encoding="utf-8")

    tool = EditTool(workspace_root=tmp_path)
    res = await tool.execute(
        file_path="code.py",
        old_string="counter = 0",
        new_string="counter = 1",
        replace_all=False,
    )

    assert res.is_error
    assert res.is_mutating
    assert "Target string found 2 times in 'code.py'" in res.result
    assert "replace_all=True" in res.result
    # Content must remain unchanged
    assert test_file.read_text(encoding="utf-8") == "counter = 0\ncounter = 0\n"


@pytest.mark.asyncio
async def test_edit_tool_replace_all_success(tmp_path: Path) -> None:
    """Verify multiple matches with replace_all=True replaces all occurrences."""
    test_file = tmp_path / "code.py"
    test_file.write_text("foo = 1\nfoo = 2\nfoo = 3\n", encoding="utf-8")

    tool = EditTool(workspace_root=tmp_path)
    res = await tool.execute(
        file_path="code.py",
        old_string="foo",
        new_string="bar",
        replace_all=True,
    )

    assert not res.is_error
    assert res.is_mutating
    assert "Successfully replaced 3 occurrence(s)" in res.result
    assert test_file.read_text(encoding="utf-8") == "bar = 1\nbar = 2\nbar = 3\n"


@pytest.mark.asyncio
async def test_edit_tool_workspace_root_confinement(tmp_path: Path) -> None:
    """Verify editing outside workspace root is blocked."""
    outside_file = tmp_path.parent / "secret.py"
    outside_file.write_text("secret = True\n", encoding="utf-8")

    tool = EditTool(workspace_root=tmp_path)
    res = await tool.execute(
        file_path="../secret.py",
        old_string="secret = True",
        new_string="secret = False",
    )

    assert res.is_error
    assert "Access denied" in res.result


@pytest.mark.asyncio
async def test_edit_tool_binary_file_protection(tmp_path: Path) -> None:
    """Verify binary file edit attempt is rejected cleanly."""
    bin_file = tmp_path / "binary.bin"
    bin_file.write_bytes(b"\x00\xff\xfe\x00")

    tool = EditTool(workspace_root=tmp_path)
    res = await tool.execute(
        file_path="binary.bin",
        old_string="dummy",
        new_string="test",
    )

    assert res.is_error
    assert "Cannot edit binary file" in res.result


def test_edit_tool_metadata_and_schema() -> None:
    """Verify EditTool metadata and parameter schema."""
    tool = EditTool()
    assert tool.name == "edit"
    assert tool.is_mutating
    schema = tool.get_schema()
    assert schema["function"]["name"] == "edit"
    assert "old_string" in schema["function"]["parameters"]["properties"]
    assert "new_string" in schema["function"]["parameters"]["properties"]
    assert "replace_all" in schema["function"]["parameters"]["properties"]
