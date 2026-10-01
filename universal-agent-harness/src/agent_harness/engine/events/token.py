"""Token delta lifecycle event."""

from typing import Literal

from agent_harness.engine.events.base import BaseAgentEvent


class TokenEvent(BaseAgentEvent):
    """Event emitted for each incremental streaming token delta."""

    type: Literal["token"] = "token"
    delta: str
