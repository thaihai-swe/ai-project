"""Universal Base Agent Harness - Model-agnostic, zero-bloat autonomous agent runtime."""

from agent_harness.constants import (
    DEFAULT_ABORT_SETTLEMENT_SLA_MS,
    DEFAULT_LOOP_LATENCY_SLA_MS,
    DEFAULT_MAX_TURNS,
    DEFAULT_TOOL_OUTPUT_LIMIT,
    DEFAULT_TOOL_OUTPUT_PREVIEW_LIMIT,
    EventType,
)
from agent_harness.engine.events import (
    AgentEndEvent,
    AgentEvent,
    AgentStartEvent,
    BaseAgentEvent,
    MessageEndEvent,
    MessageStartEvent,
    TokenEvent,
    ToolEndEvent,
    ToolPreflightEvent,
    ToolStartEvent,
    ToolUpdateEvent,
    TurnEndEvent,
    TurnStartEvent,
)
from agent_harness.engine.loop import Agent
from agent_harness.engine.messages import AgentMessage, LLMWireMessage, RoleEnum
from agent_harness.engine.session import JsonSessionStore
from agent_harness.engine.steering import AbortSignal, SteeringQueue
from agent_harness.exceptions import (
    HarnessError,
    LoopAbortedError,
    ProviderError,
    SessionPersistenceError,
    TurnLimitReachedError,
)
from agent_harness.providers.base import BaseLLMProvider, ProviderChunk
from agent_harness.providers.mock import MockLLMProvider

__version__ = "0.1.0"

__all__ = [
    "DEFAULT_ABORT_SETTLEMENT_SLA_MS",
    "DEFAULT_LOOP_LATENCY_SLA_MS",
    "DEFAULT_MAX_TURNS",
    "DEFAULT_TOOL_OUTPUT_LIMIT",
    "DEFAULT_TOOL_OUTPUT_PREVIEW_LIMIT",
    "AbortSignal",
    "Agent",
    "AgentEndEvent",
    "AgentEvent",
    "AgentMessage",
    "AgentStartEvent",
    "BaseAgentEvent",
    "BaseLLMProvider",
    "EventType",
    "HarnessError",
    "JsonSessionStore",
    "LLMWireMessage",
    "LoopAbortedError",
    "MessageEndEvent",
    "MessageStartEvent",
    "MockLLMProvider",
    "ProviderChunk",
    "ProviderError",
    "RoleEnum",
    "SessionPersistenceError",
    "SteeringQueue",
    "TokenEvent",
    "ToolEndEvent",
    "ToolPreflightEvent",
    "ToolStartEvent",
    "ToolUpdateEvent",
    "TurnEndEvent",
    "TurnLimitReachedError",
    "TurnStartEvent",
]
