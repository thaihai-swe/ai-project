"""LLMWireMessage model for external vendor projection."""

from typing import Any

from pydantic import BaseModel, ConfigDict


class LLMWireMessage(BaseModel):
    """Sanitized wire schema projected to LLM API providers."""

    model_config = ConfigDict(extra="forbid")

    role: str
    content: str | None = None
    tool_calls: list[dict[str, Any]] | None = None
    tool_call_id: str | None = None
