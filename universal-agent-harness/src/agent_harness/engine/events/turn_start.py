"""Turn start lifecycle event."""

import time
from typing import Literal

from pydantic import Field

from agent_harness.engine.events.base import BaseAgentEvent


class TurnStartEvent(BaseAgentEvent):
    """Event emitted at the start of each conversational turn."""

    type: Literal["turn_start"] = "turn_start"
    turn_index: int
    timestamp: float = Field(default_factory=time.time)
