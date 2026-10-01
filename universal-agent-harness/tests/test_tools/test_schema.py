"""Tests for BaseTool and tool schema generation."""

import pytest
from pydantic import BaseModel, Field

from agent_harness.tools.base import BaseTool
from agent_harness.tools.decorator import tool
from agent_harness.tools.result import ToolResult


class DummyInput(BaseModel):
    path: str = Field(description="Target file path")
    limit: int = Field(default=10, description="Max lines to read")


class DummyReadTool(BaseTool):
    name = "dummy_read"
    description = "Reads dummy file content"
    is_mutating = False
    parameters_schema = DummyInput

    async def execute(self, **kwargs) -> ToolResult:
        validated = self.parameters_schema(**kwargs)
        return ToolResult(
            tool_call_id="call_1",
            name=self.name,
            result=f"Read {validated.limit} lines from {validated.path}",
            is_error=False,
            is_mutating=self.is_mutating,
        )


@pytest.mark.asyncio
async def test_basetool_schema() -> None:
    tool_inst = DummyReadTool()
    schema = tool_inst.get_schema()

    assert schema["type"] == "function"
    fn = schema["function"]
    assert fn["name"] == "dummy_read"
    assert fn["description"] == "Reads dummy file content"

    params = fn["parameters"]
    assert params["type"] == "object"
    assert "path" in params["properties"]
    assert params["properties"]["path"]["type"] == "string"
    assert "limit" in params["properties"]
    assert params["properties"]["limit"]["type"] == "integer"
    assert "path" in params["required"]
    assert "limit" not in params["required"]

    result = await tool_inst.execute(path="test.txt", limit=5)
    assert isinstance(result, ToolResult)
    assert result.name == "dummy_read"
    assert result.result == "Read 5 lines from test.txt"
    assert not result.is_error
    assert not result.is_mutating


@pytest.mark.asyncio
async def test_decorator_inference() -> None:
    @tool
    def add_numbers(a: int, b: int = 5) -> int:
        """Adds two integers together."""
        return a + b

    schema = add_numbers.get_schema()
    assert schema["type"] == "function"
    assert schema["function"]["name"] == "add_numbers"
    assert schema["function"]["description"] == "Adds two integers together."

    params = schema["function"]["parameters"]
    assert params["type"] == "object"
    assert "a" in params["properties"]
    assert params["properties"]["a"]["type"] == "integer"
    assert "b" in params["properties"]
    assert params["properties"]["b"]["type"] == "integer"
    assert "a" in params["required"]
    assert "b" not in params["required"]

    result = await add_numbers.execute(a=10, b=20)
    assert isinstance(result, ToolResult)
    assert result.result == "30"
    assert not result.is_error


@pytest.mark.asyncio
async def test_async_decorator_with_mutation() -> None:
    @tool(name="delete_cache", description="Purges system cache", is_mutating=True)
    async def purge(target: str) -> str:
        return f"Cache {target} cleared"

    assert purge.is_mutating is True
    schema = purge.get_schema()
    assert schema["function"]["name"] == "delete_cache"
    assert schema["function"]["description"] == "Purges system cache"

    result = await purge.execute(target="tmp")
    assert result.name == "delete_cache"
    assert result.result == "Cache tmp cleared"
    assert result.is_mutating is True
    assert not result.is_error


@pytest.mark.asyncio
async def test_function_tool_error_handling() -> None:
    @tool
    def faulty_tool(val: int) -> int:
        return 100 // val

    result = await faulty_tool.execute(val=0)
    assert result.is_error is True
    assert "division by zero" in result.result
