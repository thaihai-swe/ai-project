"""Abort exception for agent harness."""

from agent_harness.exceptions.base import HarnessError


class LoopAbortedError(HarnessError):
    """Raised when an active conversational loop is aborted by the caller."""
