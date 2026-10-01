"""Exception raised when a tool fails execution or lookup."""

from agent_harness.exceptions.base import HarnessError


class ToolError(HarnessError):
    """Exception raised when a tool fails execution, validation, or lookup."""
