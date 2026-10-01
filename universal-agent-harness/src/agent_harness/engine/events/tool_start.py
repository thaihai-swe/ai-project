"""Tool start lifecycle event."""

import time
from typing import Literal

from pydantic import Field

from agent_harness.engine.events.base import BaseAgentEvent


class ToolStartEvent(BaseAgentEvent):
    """Event emitted immediately upon tool execution commencement."""

    type: Literal["tool_start"] = "tool_start"
    tool_call_id: str
    tool_name: str
    timestamp: float = Field(default_factory=time.time)
