"""Base event class for all agent lifecycle events."""

from pydantic import BaseModel, ConfigDict


class BaseAgentEvent(BaseModel):
    """Base class for all typed agent lifecycle events."""

    model_config = ConfigDict(extra="forbid")
