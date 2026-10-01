"""Message end lifecycle event."""

from typing import Literal

from agent_harness.engine.events.base import BaseAgentEvent


class MessageEndEvent(BaseAgentEvent):
    """Event emitted when message streaming concludes."""

    type: Literal["message_end"] = "message_end"
    full_content: str = ""
    finish_reason: str = "stop"
