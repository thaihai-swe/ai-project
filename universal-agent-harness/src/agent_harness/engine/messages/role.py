"""Role enumeration for agent messages."""

from enum import Enum


class RoleEnum(str, Enum):
    """Supported agent message roles."""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"
    TOOL_RESULT = "tool_result"
    NOTIFICATION = "notification"
