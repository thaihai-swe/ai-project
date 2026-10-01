"""Universal Base Agent Harness - Typed Lifecycle Event Stream."""

from typing import Annotated

from pydantic import Field

from agent_harness.engine.events.agent_end import AgentEndEvent
from agent_harness.engine.events.agent_start import AgentStartEvent
from agent_harness.engine.events.base import BaseAgentEvent
from agent_harness.engine.events.message_end import MessageEndEvent
from agent_harness.engine.events.message_start import MessageStartEvent
from agent_harness.engine.events.token import TokenEvent
from agent_harness.engine.events.tool_end import ToolEndEvent
from agent_harness.engine.events.tool_preflight import ToolPreflightEvent
from agent_harness.engine.events.tool_start import ToolStartEvent
from agent_harness.engine.events.tool_update import ToolUpdateEvent
from agent_harness.engine.events.turn_end import TurnEndEvent
from agent_harness.engine.events.turn_start import TurnStartEvent

AgentEvent = Annotated[
    AgentStartEvent
    | TurnStartEvent
    | MessageStartEvent
    | TokenEvent
    | MessageEndEvent
    | ToolPreflightEvent
    | ToolStartEvent
    | ToolUpdateEvent
    | ToolEndEvent
    | TurnEndEvent
    | AgentEndEvent,
    Field(discriminator="type"),
]

__all__ = [
    "AgentEndEvent",
    "AgentEvent",
    "AgentStartEvent",
    "BaseAgentEvent",
    "MessageEndEvent",
    "MessageStartEvent",
    "TokenEvent",
    "ToolEndEvent",
    "ToolPreflightEvent",
    "ToolStartEvent",
    "ToolUpdateEvent",
    "TurnEndEvent",
    "TurnStartEvent",
]
