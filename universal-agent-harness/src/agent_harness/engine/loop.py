"""Universal Base Agent Harness - Asynchronous Coroutine While-Loop (PRD §3.1, §4, §5, AC-001, AC-003, AC-008).

Pure Python 3.11+ asyncio while-loop yielding typed AgentEvents, dequeuing in-flight steering,
enforcing turn limits, and persisting session history to JSON files.
"""

from __future__ import annotations

import uuid
from collections.abc import AsyncGenerator
from pathlib import Path

from agent_harness.constants import DEFAULT_MAX_TURNS
from agent_harness.engine.events import (
    AgentEndEvent,
    AgentEvent,
    AgentStartEvent,
    MessageEndEvent,
    MessageStartEvent,
    TokenEvent,
    ToolEndEvent,
    ToolPreflightEvent,
    ToolStartEvent,
    TurnEndEvent,
    TurnStartEvent,
)
from agent_harness.engine.messages import AgentMessage, RoleEnum
from agent_harness.engine.session import JsonSessionStore
from agent_harness.engine.steering import AbortSignal, SteeringQueue
from agent_harness.providers.base import BaseLLMProvider
from agent_harness.tools.registry import ToolRegistry


class Agent:
    """Core autonomous agent orchestrator."""

    def __init__(
        self,
        provider: BaseLLMProvider,
        system_prompt: str = "You are a helpful assistant.",
        max_turns: int = DEFAULT_MAX_TURNS,
        session_id: str | None = None,
        session_dir: Path | str | None = None,
        tools: ToolRegistry | None = None,
    ) -> None:
        self.provider = provider
        self.system_prompt = system_prompt
        self.max_turns = max_turns
        self.session_id = session_id or str(uuid.uuid4())
        self.tools = tools
        self.session_store = (
            JsonSessionStore(storage_dir=session_dir)
            if session_dir is not None
            else None
        )

        self.steering_queue = SteeringQueue()
        self.abort_signal = AbortSignal()
        self.history: list[AgentMessage] = []

        # Load existing session if present, else seed system prompt
        if self.session_store and self.session_store.exists(self.session_id):
            self.history, _ = self.session_store.load(self.session_id)
        else:
            if self.system_prompt:
                self.history.append(
                    AgentMessage(role=RoleEnum.SYSTEM, content=self.system_prompt)
                )

    def steer(self, guidance: str) -> None:
        """Injects steering guidance to be consumed at the immediate next turn boundary."""
        self.steering_queue.put(guidance)

    def abort(self) -> None:
        """Triggers out-of-band mid-flight abort signal."""
        self.abort_signal.abort()

    def _persist_history(self) -> None:
        """Persists conversational history if a session store is configured."""
        if self.session_store:
            self.session_store.save(self.session_id, self.history)

    async def prompt(self, user_input: str) -> AsyncGenerator[AgentEvent, None]:
        """Asynchronously executes conversational turns, yielding typed AgentEvents.

        Enforces < 5.0ms per-turn dispatch overhead and strict event ordering.
        """
        # Reset abort signal for new run if previously set
        if self.abort_signal.is_set():
            self.abort_signal = AbortSignal()

        tools_declared = [t.name for t in self.tools.list_tools()] if self.tools else []
        yield AgentStartEvent(
            session_id=self.session_id,
            model=getattr(self.provider, "model", "default"),
            tools_declared=tools_declared,
        )

        if self.abort_signal.is_set():
            yield AgentEndEvent(final_status="cancelled")
            return

        # Append initial user message
        self.history.append(AgentMessage(role=RoleEnum.USER, content=user_input))
        self._persist_history()

        turn_index = 0
        while turn_index < self.max_turns:
            if self.abort_signal.is_set():
                yield AgentEndEvent(final_status="cancelled")
                return

            yield TurnStartEvent(turn_index=turn_index)

            # Drain any pending in-flight steering
            steering_items = self.steering_queue.drain()
            for guidance in steering_items:
                self.history.append(
                    AgentMessage(
                        role=RoleEnum.USER,
                        content=f"[Steering Guidance]: {guidance}",
                        tags=["steering"],
                    )
                )

            # Project internal DAG history to vendor wire format
            wire_messages = [m.to_wire() for m in self.history]

            yield MessageStartEvent(role="assistant")

            accumulated_deltas: list[str] = []
            accumulated_tool_calls: list[dict] = []
            finish_reason: str = "stop"

            try:
                async for chunk in self.provider.stream_completion(
                    messages=wire_messages,
                    abort_signal=self.abort_signal,
                ):
                    if self.abort_signal.is_set():
                        break

                    if chunk.delta:
                        accumulated_deltas.append(chunk.delta)
                        yield TokenEvent(delta=chunk.delta)

                    if chunk.tool_calls:
                        accumulated_tool_calls.extend(chunk.tool_calls)

                    if chunk.finish_reason:
                        finish_reason = chunk.finish_reason
            except Exception:
                yield AgentEndEvent(final_status="error")
                raise

            if self.abort_signal.is_set():
                yield AgentEndEvent(final_status="cancelled")
                return

            full_text = "".join(accumulated_deltas)
            assistant_content = full_text if full_text else None

            # Append assistant message to internal history
            asst_message = AgentMessage(
                role=RoleEnum.ASSISTANT,
                content=assistant_content,
                tool_calls=accumulated_tool_calls or None,
            )
            self.history.append(asst_message)

            yield MessageEndEvent(full_content=full_text, finish_reason=finish_reason)
            yield TurnEndEvent(turn_index=turn_index, token_usage={})

            self._persist_history()

            # If tool calls were emitted, execute tools and loop
            if finish_reason == "tool_calls" and accumulated_tool_calls:
                if self.tools:
                    for call in accumulated_tool_calls:
                        yield ToolPreflightEvent(
                            tool_call_id=call.get("id", ""),
                            tool_name=call.get("name", ""),
                            args=call.get("arguments", {})
                            if isinstance(call.get("arguments"), dict)
                            else {},
                        )
                        yield ToolStartEvent(
                            tool_call_id=call.get("id", ""),
                            tool_name=call.get("name", ""),
                        )

                    tool_results = await self.tools.execute_calls(accumulated_tool_calls)

                    for res in tool_results:
                        yield ToolEndEvent(
                            tool_call_id=res.tool_call_id,
                            result=res.result,
                            is_error=res.is_error,
                            duration_ms=res.duration_ms,
                        )
                        self.history.append(
                            AgentMessage(
                                role=RoleEnum.TOOL,
                                content=res.result,
                                tool_call_id=res.tool_call_id,
                            )
                        )

                    self._persist_history()

                    if any(r.terminate for r in tool_results):
                        yield AgentEndEvent(final_status="completed")
                        return

                turn_index += 1
                continue

            yield AgentEndEvent(final_status="completed")
            return

        # Turn limit reached
        yield AgentEndEvent(final_status="turn_limit_reached")
