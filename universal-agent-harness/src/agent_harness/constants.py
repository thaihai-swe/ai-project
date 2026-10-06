"""Universal Base Agent Harness - Constants and Universal Defaults."""

from enum import Enum


class EventType(str, Enum):
    """PRD §4 End-to-End Lifecycle Event Types."""

    AGENT_START = "agent_start"
    TURN_START = "turn_start"
    MESSAGE_START = "message_start"
    TOKEN = "token"
    MESSAGE_END = "message_end"
    TOOL_PREFLIGHT = "tool_preflight"
    TOOL_START = "tool_start"
    TOOL_UPDATE = "tool_update"
    TOOL_END = "tool_end"
    TURN_END = "turn_end"
    AGENT_END = "agent_end"


# Default SLAs & Safeguards (PRD §5)
DEFAULT_MAX_TURNS: int = 10
DEFAULT_LOOP_LATENCY_SLA_MS: float = 5.0
DEFAULT_ABORT_SETTLEMENT_SLA_MS: float = 50.0
DEFAULT_TOOL_OUTPUT_LIMIT: int = 10_000
DEFAULT_TOOL_OUTPUT_PREVIEW_LIMIT: int = 1_500

# Default Storage Locations
DEFAULT_HARNESS_DIR: str = ".agent-harness"
DEFAULT_SESSIONS_DIR: str = ".agent-harness/sessions"
