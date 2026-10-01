"""Tool end lifecycle event."""

from typing import Literal

from agent_harness.engine.events.base import BaseAgentEvent


class ToolEndEvent(BaseAgentEvent):
    """Event emitted upon tool completion or error."""

    type: Literal["tool_end"] = "tool_end"
    tool_call_id: str
    result: str = ""
    is_error: bool = False
    duration_ms: int = 0
