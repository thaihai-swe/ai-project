"""Turn end lifecycle event."""

from typing import Literal

from pydantic import Field

from agent_harness.engine.events.base import BaseAgentEvent


class TurnEndEvent(BaseAgentEvent):
    """Event emitted at the conclusion of each turn with token usage."""

    type: Literal["turn_end"] = "turn_end"
    turn_index: int
    token_usage: dict[str, int] = Field(default_factory=dict)
