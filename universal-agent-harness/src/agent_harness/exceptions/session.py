"""Session persistence exception for agent harness."""

from agent_harness.exceptions.base import HarnessError


class SessionPersistenceError(HarnessError):
    """Raised when a session JSON file cannot be atomically saved or loaded."""
