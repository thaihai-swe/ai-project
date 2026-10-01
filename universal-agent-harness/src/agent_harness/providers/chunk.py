"""ProviderChunk model for streaming LLM provider deltas."""

from typing import Any

from pydantic import BaseModel, ConfigDict


class ProviderChunk(BaseModel):
    """Incremental chunk emitted by an LLM provider stream."""

    model_config = ConfigDict(extra="forbid")

    delta: str = ""
    tool_calls: list[dict[str, Any]] | None = None
    finish_reason: str | None = None
    usage: dict[str, int] | None = None
