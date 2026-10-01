"""Universal Base Agent Harness - Model Abstraction Seam (PRD §3.12, AC-006)."""

from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator
from typing import Any

from agent_harness.engine.messages.wire import LLMWireMessage
from agent_harness.providers.chunk import ProviderChunk


class BaseLLMProvider(ABC):
    """Abstract interface for all model providers (Mock, OpenAI, Anthropic, Ollama)."""

    @abstractmethod
    async def stream_completion(
        self,
        messages: list[LLMWireMessage],
        tools: list[dict[str, Any]] | None = None,
        abort_signal: Any = None,
    ) -> AsyncGenerator[ProviderChunk, None]:
        """Asynchronously streams completion chunks for the given wire messages."""
        yield ProviderChunk()  # pragma: no cover
