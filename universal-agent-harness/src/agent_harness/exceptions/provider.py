"""Provider exception for agent harness."""

from agent_harness.exceptions.base import HarnessError


class ProviderError(HarnessError):
    """Raised when an LLM provider fails to stream or complete a prompt."""
