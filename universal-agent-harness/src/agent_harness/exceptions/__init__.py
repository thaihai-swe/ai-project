"""Universal Base Agent Harness - Custom Exceptions."""

from agent_harness.exceptions.abort import LoopAbortedError
from agent_harness.exceptions.base import HarnessError
from agent_harness.exceptions.provider import ProviderError
from agent_harness.exceptions.session import SessionPersistenceError
from agent_harness.exceptions.tool import ToolError
from agent_harness.exceptions.turn_limit import TurnLimitReachedError

__all__ = [
    "HarnessError",
    "LoopAbortedError",
    "ProviderError",
    "SessionPersistenceError",
    "ToolError",
    "TurnLimitReachedError",
]
