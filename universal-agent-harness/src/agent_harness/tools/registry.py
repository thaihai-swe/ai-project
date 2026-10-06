"""Tool registry and execution barrier dispatcher."""

from __future__ import annotations

import asyncio
import json
from typing import TYPE_CHECKING, Any

from agent_harness.exceptions.tool import ToolError
from agent_harness.tools.base import BaseTool
from agent_harness.tools.repair import JSONRepairEngine
from agent_harness.tools.result import ToolResult

if TYPE_CHECKING:
    from agent_harness.tools.catalog import ToolCatalog


class ToolRegistry:
    """Manages active tool inventory and dispatches calls with concurrency barriers."""

    def __init__(self) -> None:
        self._tools: dict[str, BaseTool] = {}
        self._tier2_names: set[str] = set()

    def register(self, tool: BaseTool, is_tier2: bool = False) -> None:
        """Registers a tool in the registry. Raises ValueError on duplicate names."""
        if tool.name in self._tools:
            raise ValueError(f"Tool with name '{tool.name}' is already registered.")
        self._tools[tool.name] = tool
        if is_tier2:
            self._tier2_names.add(tool.name)
        else:
            self._tier2_names.discard(tool.name)

    def mount(self, tool: BaseTool) -> None:
        """Mounts a tool as an active Tier-2 tool."""
        self._tools[tool.name] = tool
        self._tier2_names.add(tool.name)

    def mount_from_catalog(self, catalog: ToolCatalog, name: str) -> BaseTool:
        """Retrieves a tool from the catalog and mounts it as an active Tier-2 tool."""
        tool = catalog.get(name)
        self.mount(tool)
        return tool

    def unmount(self, name: str) -> None:
        """Removes a tool from the registry. Raises ToolError if not found."""
        if name not in self._tools:
            raise ToolError(f"Tool '{name}' not found in registry.")
        del self._tools[name]
        self._tier2_names.discard(name)

    def evict_tier2(self) -> list[str]:
        """Evicts all active Tier-2 tools from the registry.

        Returns:
            List of evicted tool names.
        """
        evicted = list(self._tier2_names)
        for name in evicted:
            self._tools.pop(name, None)
        self._tier2_names.clear()
        return evicted

    def list_tier1_tools(self) -> list[BaseTool]:
        """Returns registered baseline Tier-1 tool instances."""
        return [tool for name, tool in self._tools.items() if name not in self._tier2_names]

    def list_tier2_tools(self) -> list[BaseTool]:
        """Returns dynamically mounted Tier-2 tool instances."""
        return [tool for name, tool in self._tools.items() if name in self._tier2_names]

    def is_tier2(self, name: str) -> bool:
        """Returns True if the tool is currently marked as Tier-2."""
        return name in self._tier2_names

    def get(self, name: str) -> BaseTool:
        """Retrieves a tool by name. Raises ToolError if not found."""
        if name not in self._tools:
            raise ToolError(f"Tool '{name}' not found in registry.")
        return self._tools[name]

    def has_tool(self, name: str) -> bool:
        """Returns True if the tool name is registered."""
        return name in self._tools

    def list_tools(self) -> list[BaseTool]:
        """Returns all registered tool instances."""
        return list(self._tools.values())

    def list_schemas(self) -> list[dict[str, Any]]:
        """Exports standard OpenAI/Anthropic tool schemas for all registered tools."""
        return [tool.get_schema() for tool in self._tools.values()]

    async def execute_call(
        self,
        tool_call_id: str,
        name: str,
        raw_args: str | dict[str, Any],
    ) -> ToolResult:
        """Executes a single tool call with JSON healing and error handling."""
        if not self.has_tool(name):
            return ToolResult(
                tool_call_id=tool_call_id,
                name=name,
                result=f"Error: Tool '{name}' not found in registry.",
                is_error=True,
            )

        tool = self.get(name)

        parsed_args: dict[str, Any]
        if isinstance(raw_args, dict):
            parsed_args = raw_args
        else:
            try:
                parsed_args = JSONRepairEngine.repair(raw_args)
            except (json.JSONDecodeError, ValueError) as exc:
                return ToolResult(
                    tool_call_id=tool_call_id,
                    name=name,
                    result=f"JSON Repair Error: {exc}",
                    is_error=True,
                    is_mutating=tool.is_mutating,
                )

        try:
            return await tool.execute(tool_call_id=tool_call_id, **parsed_args)
        except Exception as exc:  # noqa: BLE001
            return ToolResult(
                tool_call_id=tool_call_id,
                name=name,
                result=f"Execution Error: {exc}",
                is_error=True,
                is_mutating=tool.is_mutating,
            )

    async def execute_calls(
        self,
        tool_calls: list[dict[str, Any]],
    ) -> list[ToolResult]:
        """Dispatches multiple tool calls in a turn with concurrency barriers.

        - If all calls are for non-mutating tools: executes concurrently via asyncio.gather.
        - If any call is for a mutating tool: executes sequentially behind a barrier.
        """
        if not tool_calls:
            return []

        all_non_mutating = True
        for call in tool_calls:
            name = call.get("name", "")
            if not self.has_tool(name) or self.get(name).is_mutating:
                all_non_mutating = False
                break

        if all_non_mutating:
            tasks = [
                self.execute_call(
                    tool_call_id=call.get("id", f"call_{i}"),
                    name=call.get("name", ""),
                    raw_args=call.get("arguments", {}),
                )
                for i, call in enumerate(tool_calls)
            ]
            return list(await asyncio.gather(*tasks))

        # Mutating tool detected: enforce serial execution barrier
        results: list[ToolResult] = []
        for i, call in enumerate(tool_calls):
            res = await self.execute_call(
                tool_call_id=call.get("id", f"call_{i}"),
                name=call.get("name", ""),
                raw_args=call.get("arguments", {}),
            )
            results.append(res)
        return results
