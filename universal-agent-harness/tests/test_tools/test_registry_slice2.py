"""Tests for ToolRegistry progressive disclosure, mounting, and Tier-2 eviction."""

import pytest
from pydantic import BaseModel

from agent_harness.exceptions.tool import ToolError
from agent_harness.tools.base import BaseTool
from agent_harness.tools.catalog import ToolCatalog
from agent_harness.tools.registry import ToolRegistry
from agent_harness.tools.result import ToolResult


class DummyBaselineTool(BaseTool):
    name: str = "baseline_tool"
    description: str = "A core baseline Tier-1 tool."
    is_mutating: bool = False
    parameters_schema: type[BaseModel] = BaseModel

    async def execute(self, tool_call_id: str = "", **kwargs: object) -> ToolResult:
        return ToolResult(tool_call_id=tool_call_id, name=self.name, result="baseline ok")


class DummyDeferredTool(BaseTool):
    name: str = "specialized_tool"
    description: str = "A specialized Tier-2 tool."
    is_mutating: bool = False
    parameters_schema: type[BaseModel] = BaseModel

    async def execute(self, tool_call_id: str = "", **kwargs: object) -> ToolResult:
        return ToolResult(tool_call_id=tool_call_id, name=self.name, result="specialized ok")


@pytest.mark.asyncio
async def test_progressive_mounting_from_catalog() -> None:
    """Verifies AC-001 and AC-002: Deferred tools can be mounted dynamically and executed."""
    registry = ToolRegistry()
    catalog = ToolCatalog()

    baseline = DummyBaselineTool()
    deferred = DummyDeferredTool()

    registry.register(baseline)
    catalog.register(deferred)

    # Initially, only baseline is active in registry
    assert registry.has_tool("baseline_tool") is True
    assert registry.has_tool("specialized_tool") is False
    assert len(registry.list_schemas()) == 1

    # Mount deferred tool from catalog
    mounted = registry.mount_from_catalog(catalog, "specialized_tool")
    assert mounted is deferred

    # Now active in registry and executable
    assert registry.has_tool("specialized_tool") is True
    assert registry.is_tier2("specialized_tool") is True
    assert registry.is_tier2("baseline_tool") is False
    assert len(registry.list_schemas()) == 2

    # Execute mounted tool
    res = await registry.execute_call("call_1", "specialized_tool", {})
    assert res.result == "specialized ok"
    assert not res.is_error


def test_tier_lists_and_unmount() -> None:
    """Verifies tier separation listing and targeted unmounting."""
    registry = ToolRegistry()
    baseline = DummyBaselineTool()
    deferred = DummyDeferredTool()

    registry.register(baseline)
    registry.mount(deferred)

    assert [t.name for t in registry.list_tier1_tools()] == ["baseline_tool"]
    assert [t.name for t in registry.list_tier2_tools()] == ["specialized_tool"]

    # Unmount specialized tool
    registry.unmount("specialized_tool")
    assert not registry.has_tool("specialized_tool")
    assert registry.list_tier2_tools() == []

    # Unmounting nonexistent tool raises ToolError
    with pytest.raises(ToolError):
        registry.unmount("nonexistent")


def test_evict_tier2_and_idempotency() -> None:
    """Verifies AC-007 and AC-008: evict_tier2 removes only Tier-2 and is idempotent."""
    registry = ToolRegistry()
    baseline = DummyBaselineTool()
    deferred = DummyDeferredTool()

    registry.register(baseline)
    registry.mount(deferred)

    # Evict Tier-2 tools
    evicted = registry.evict_tier2()
    assert evicted == ["specialized_tool"]

    # Baseline remains registered and intact
    assert registry.has_tool("baseline_tool") is True
    assert not registry.has_tool("specialized_tool")
    assert len(registry.list_tools()) == 1

    # Idempotent: repeated eviction returns empty list without error
    second_evicted = registry.evict_tier2()
    assert second_evicted == []
    assert registry.has_tool("baseline_tool") is True
