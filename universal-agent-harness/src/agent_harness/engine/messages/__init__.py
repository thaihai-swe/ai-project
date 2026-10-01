"""Universal Base Agent Harness - Messages Package."""

from agent_harness.engine.messages.agent_message import AgentMessage
from agent_harness.engine.messages.role import RoleEnum
from agent_harness.engine.messages.wire import LLMWireMessage

__all__ = [
    "AgentMessage",
    "LLMWireMessage",
    "RoleEnum",
]
