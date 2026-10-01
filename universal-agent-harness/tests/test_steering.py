"""Tests for SteeringQueue and AbortSignal (AC-005, AC-007)."""

import asyncio
import time

import pytest

from agent_harness.engine.steering import AbortSignal, SteeringQueue
from agent_harness.exceptions import LoopAbortedError


def test_steering_queue_fifo_drain():
    queue = SteeringQueue()
    assert queue.is_empty()

    queue.put("Instruction 1")
    queue.put("Instruction 2")
    assert not queue.is_empty()

    drained = queue.drain()
    assert drained == ["Instruction 1", "Instruction 2"]
    assert queue.is_empty()

    # Subsequent drain returns empty list
    assert queue.drain() == []


@pytest.mark.asyncio
async def test_abort_signal_lifecycle():
    signal = AbortSignal()
    assert not signal.is_set()

    # check_aborted does not raise when not set
    signal.check_aborted()

    signal.abort()
    assert signal.is_set()

    with pytest.raises(LoopAbortedError, match="Operation was aborted"):
        signal.check_aborted()


@pytest.mark.asyncio
async def test_abort_signal_concurrent_wait():
    signal = AbortSignal()

    async def abort_after_delay():
        await asyncio.sleep(0.01)
        signal.abort()

    start = time.perf_counter()
    task = asyncio.create_task(abort_after_delay())
    await signal.wait()
    await task
    elapsed_ms = (time.perf_counter() - start) * 1000

    assert signal.is_set()
    assert elapsed_ms < 50.0  # SLA < 50ms (NFR-02)
