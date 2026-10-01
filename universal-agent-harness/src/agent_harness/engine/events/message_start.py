"""Message start lifecycle event."""

from typing import Literal

from agent_harness.engine.events.base import BaseAgentEvent


class MessageStartEvent(BaseAgentEvent):
    """Event emitted when message streaming begins."""

    type: Literal["message_start"] = "message_start"
    role: str
