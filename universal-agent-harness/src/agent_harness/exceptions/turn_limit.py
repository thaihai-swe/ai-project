"""Turn limit exception for agent harness."""

from agent_harness.exceptions.base import HarnessError


class TurnLimitReachedError(HarnessError):
    """Raised when an autonomous turn sequence exceeds configured max_turns safeguard."""
