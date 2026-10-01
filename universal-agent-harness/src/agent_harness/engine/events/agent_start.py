"""Agent start lifecycle event."""

from typing import Literal

from pydantic import Field

from agent_harness.engine.events.base import BaseAgentEvent


class AgentStartEvent(BaseAgentEvent):
    """Event emitted at the beginning of an agent session."""

    type: Literal["agent_start"] = "agent_start"
    session_id: str
    model: str = "default"
    tools_declared: list[str] = Field(default_factory=list)
