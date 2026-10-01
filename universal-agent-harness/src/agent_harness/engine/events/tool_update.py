"""Tool update lifecycle event."""

from typing import Literal

from agent_harness.engine.events.base import BaseAgentEvent


class ToolUpdateEvent(BaseAgentEvent):
    """Event emitted during long-running tool streaming or progress updates."""

    type: Literal["tool_update"] = "tool_update"
    tool_call_id: str
    partial_output: str
