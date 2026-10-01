"""Tool preflight lifecycle event."""

from typing import Any, Literal

from pydantic import Field

from agent_harness.engine.events.base import BaseAgentEvent


class ToolPreflightEvent(BaseAgentEvent):
    """Event emitted before tool invocation for policy check and human-in-the-loop review."""

    type: Literal["tool_preflight"] = "tool_preflight"
    tool_call_id: str
    tool_name: str
    args: dict[str, Any] = Field(default_factory=dict)
    requires_approval: bool = False
