"""Performance SLA & Architectural Invariant Tests (AC-003, AC-007, NFR-01 to NFR-05)."""

import sys
import time

import pytest

from agent_harness.engine.loop import Agent
from agent_harness.providers.mock import MockLLMProvider


@pytest.mark.asyncio
async def test_sub_5ms_loop_latency_sla():
    """AC-003, NFR-01: Per-turn loop overhead must be strictly <= 5.0ms."""
    provider = MockLLMProvider()
    agent = Agent(provider=provider, system_prompt="")

    # Warmup
    provider.enqueue_assistant_reply("warmup")
    async for _ in agent.prompt("hi"):
        pass

    iterations = 50
    for _ in range(iterations):
        provider.enqueue_assistant_reply("fast response")

    start = time.perf_counter()
    for _ in range(iterations):
        async for _ in agent.prompt("test turn"):
            pass
    total_duration = time.perf_counter() - start

    mean_latency_ms = (total_duration / iterations) * 1000
    print(f"\nMean turn latency: {mean_latency_ms:.3f} ms")
    assert mean_latency_ms <= 5.0, (
        f"Loop latency overhead {mean_latency_ms:.2f}ms exceeded 5.0ms SLA"
    )


@pytest.mark.asyncio
async def test_abort_settlement_sla():
    """AC-007, NFR-02: Abort signal must halt loop in < 50ms."""
    provider = MockLLMProvider(delay_per_token=0.01)
    provider.enqueue_token_stream(
        ["tok1", "tok2", "tok3", "tok4", "tok5", "tok6", "tok7", "tok8", "tok9"]
    )

    agent = Agent(provider=provider)

    abort_timestamp = 0.0
    settled_timestamp = 0.0

    async def run():
        nonlocal abort_timestamp, settled_timestamp
        async for event in agent.prompt("run"):
            if event.type == "token" and abort_timestamp == 0.0:
                abort_timestamp = time.perf_counter()
                agent.abort()
        settled_timestamp = time.perf_counter()

    await run()
    settlement_ms = (settled_timestamp - abort_timestamp) * 1000
    print(f"\nAbort settlement time: {settlement_ms:.3f} ms")
    assert settlement_ms < 50.0, (
        f"Abort settlement took {settlement_ms:.2f}ms, exceeding 50ms SLA"
    )


def test_zero_high_level_frameworks_invariant():
    """NFR-05: Strictly zero high-level orchestration frameworks allowed."""
    forbidden = [
        "langchain",
        "autogen",
        "crewai",
        "llama_index",
        "semantic_kernel",
        "dspy",
    ]

    for framework in forbidden:
        assert framework not in sys.modules, (
            f"Forbidden framework {framework} is loaded in sys.modules"
        )
