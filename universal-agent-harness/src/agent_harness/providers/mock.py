"""Universal Base Agent Harness - Deterministic Mock LLM Provider (PRD §3.12, §5 #6, AC-006).

Enables 100% offline unit, integration, and performance testing with $0 API token spend.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncGenerator
from typing import Any

from agent_harness.engine.messages.wire import LLMWireMessage
from agent_harness.providers.base import BaseLLMProvider
from agent_harness.providers.chunk import ProviderChunk


class MockLLMProvider(BaseLLMProvider):
    """Deterministic scriptable test double simulating streaming responses and tool calls."""

    def __init__(self, delay_per_token: float = 0.0):
        self.delay_per_token = delay_per_token
        self._queue: list[list[ProviderChunk] | Exception] = []
        self.recorded_prompts: list[list[LLMWireMessage]] = []

    def enqueue_token_stream(
        self, tokens: list[str], finish_reason: str = "stop"
    ) -> None:
        """Enqueues a sequence of text token deltas."""
        chunks: list[ProviderChunk] = []
        for i, token in enumerate(tokens):
            is_last = i == len(tokens) - 1
            chunks.append(
                ProviderChunk(
                    delta=token,
                    finish_reason=finish_reason if is_last else None,
                )
            )
        self._queue.append(chunks)

    def enqueue_tool_call(
        self,
        tool_call_id: str,
        tool_name: str,
        args: dict[str, Any],
    ) -> None:
        """Enqueues a simulated model tool call chunk."""
        chunk = ProviderChunk(
            delta="",
            tool_calls=[{"id": tool_call_id, "name": tool_name, "arguments": args}],
            finish_reason="tool_calls",
        )
        self._queue.append([chunk])

    def enqueue_assistant_reply(self, text: str) -> None:
        """Convenience method to enqueue a single completed assistant reply."""
        self._queue.append([ProviderChunk(delta=text, finish_reason="stop")])

    def enqueue_error(self, exc: Exception) -> None:
        """Enqueues an exception to be raised when the next stream is requested."""
        self._queue.append(exc)

    async def stream_completion(
        self,
        messages: list[LLMWireMessage],
        tools: list[dict[str, Any]] | None = None,
        abort_signal: Any = None,
    ) -> AsyncGenerator[ProviderChunk, None]:
        """Streams pre-enqueued chunks, or defaults to an empty stop chunk if queue is empty."""
        # Record input messages for test assertions
        self.recorded_prompts.append([m.model_copy() for m in messages])

        if not self._queue:
            yield ProviderChunk(delta="", finish_reason="stop")
            return

        item = self._queue.pop(0)
        if isinstance(item, Exception):
            raise item

        for chunk in item:
            if (
                abort_signal is not None
                and getattr(abort_signal, "is_set", lambda: False)()
            ):
                break
            if self.delay_per_token > 0:
                await asyncio.sleep(self.delay_per_token)
            yield chunk
