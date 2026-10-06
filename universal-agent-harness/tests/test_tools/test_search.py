"""Tests for ToolSearchTool meta-tool and automatic tool mounting."""

import pytest
from pydantic import BaseModel, Field

from agent_harness.tools.base import BaseTool
from agent_harness.tools.catalog import ToolCatalog
from agent_harness.tools.registry import ToolRegistry
from agent_harness.tools.result import ToolResult
from agent_harness.tools.search import ToolSearchTool


class DummyFileReadParams(BaseModel):
    path: str = Field(description="File system path to read.")


class DummyFileReadTool(BaseTool):
    name: str = "read_file"
    description: str = "Read full contents of a file on local filesystem."
    is_mutating: bool = False
    parameters_schema: type[BaseModel] = DummyFileReadParams

    async def execute(self, tool_call_id: str = "", **kwargs: object) -> ToolResult:
        return ToolResult(tool_call_id=tool_call_id, name=self.name, result="content")


@pytest.mark.asyncio
async def test_tool_search_auto_mount() -> None:
    """Verifies AC-004: tool_search discovers matching tools and mounts them into registry."""
    catalog = ToolCatalog()
    registry = ToolRegistry()

    file_tool = DummyFileReadTool()
    catalog.register(file_tool)

    search_tool = ToolSearchTool(catalog=catalog, registry=registry)

    # Initial state: tool is not mounted in registry
    assert not registry.has_tool("read_file")

    # Execute search for "filesystem read"
    res = await search_tool.execute(tool_call_id="call_s1", query="filesystem read", limit=5)

    assert not res.is_error
    assert "read_file" in res.result
    assert "Mounted 1 tool" in res.result

    # Tool is now mounted into the active registry
    assert registry.has_tool("read_file") is True
    assert registry.is_tier2("read_file") is True
    assert len(registry.list_schemas()) == 1


@pytest.mark.asyncio
async def test_tool_search_zero_match() -> None:
    """Verifies AC-005: Zero match query returns diagnostic text without error and leaves registry unchanged."""
    catalog = ToolCatalog()
    registry = ToolRegistry()

    file_tool = DummyFileReadTool()
    catalog.register(file_tool)

    search_tool = ToolSearchTool(catalog=catalog, registry=registry)

    res = await search_tool.execute(tool_call_id="call_s2", query="completely_nonexistent_xyz", limit=5)

    assert not res.is_error
    assert "No tools found matching 'completely_nonexistent_xyz'" in res.result

    # Registry has not mounted any tools
    assert len(registry.list_tools()) == 0
    assert not registry.has_tool("read_file")


def test_tool_search_schema_format() -> None:
    """Verifies schema structure of the tool_search meta-tool."""
    catalog = ToolCatalog()
    registry = ToolRegistry()
    search_tool = ToolSearchTool(catalog=catalog, registry=registry)

    schema = search_tool.get_schema()
    fn = schema["function"]
    assert fn["name"] == "tool_search"
    props = fn["parameters"]["properties"]
    assert "query" in props
    assert "limit" in props
    assert "query" in fn["parameters"]["required"]
