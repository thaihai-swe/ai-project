"""Concrete BaseTool adapter wrapping Python callables."""

import inspect
import time
from collections.abc import Callable
from typing import Any

from pydantic import BaseModel

from agent_harness.tools.base import BaseTool
from agent_harness.tools.result import ToolResult


class FunctionTool(BaseTool):
    """Adapter wrapping a synchronous or asynchronous callable as a BaseTool."""

    def __init__(
        self,
        name: str,
        description: str,
        func: Callable[..., Any],
        parameters_schema: type[BaseModel],
        is_mutating: bool = False,
    ) -> None:
        self.name = name
        self.description = description
        self.func = func
        self.parameters_schema = parameters_schema
        self.is_mutating = is_mutating

    async def execute(self, **kwargs: Any) -> ToolResult:
        """Executes the wrapped callable with parameter validation."""
        start_time = time.perf_counter()
        tool_call_id = kwargs.pop("tool_call_id", "")
        try:
            validated = self.parameters_schema(**kwargs)
            validated_kwargs = validated.model_dump()
            if inspect.iscoroutinefunction(self.func):
                output = await self.func(**validated_kwargs)
            else:
                output = self.func(**validated_kwargs)

            duration_ms = int((time.perf_counter() - start_time) * 1000)

            if isinstance(output, ToolResult):
                output.duration_ms = duration_ms
                if not output.tool_call_id and tool_call_id:
                    output.tool_call_id = tool_call_id
                return output

            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                result=str(output) if output is not None else "",
                is_error=False,
                duration_ms=duration_ms,
                is_mutating=self.is_mutating,
            )
        except Exception as exc:  # noqa: BLE001
            duration_ms = int((time.perf_counter() - start_time) * 1000)
            return ToolResult(
                tool_call_id=tool_call_id,
                name=self.name,
                result=f"Error: {exc}",
                is_error=True,
                duration_ms=duration_ms,
                is_mutating=self.is_mutating,
            )
