"""Agent end lifecycle event."""

from typing import Literal

from agent_harness.engine.events.base import BaseAgentEvent


class AgentEndEvent(BaseAgentEvent):
    """Event emitted at the terminal boundary of an agent execution."""

    type: Literal["agent_end"] = "agent_end"
    final_status: Literal["completed", "cancelled", "error", "turn_limit_reached"] = (
        "completed"
    )
