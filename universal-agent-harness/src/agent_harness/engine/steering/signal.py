"""Abort signal for rapid mid-flight cancellation."""

import asyncio

from agent_harness.exceptions.abort import LoopAbortedError


class AbortSignal:
    """Thread-safe cancellation signal providing immediate out-of-band loop termination."""

    def __init__(self) -> None:
        self._event = asyncio.Event()

    def abort(self) -> None:
        """Sets the abort signal, notifying all listeners immediately."""
        self._event.set()

    def is_set(self) -> bool:
        """Checks if cancellation has been requested."""
        return self._event.is_set()

    def check_aborted(self) -> None:
        """Raises LoopAbortedError if the abort signal has been set."""
        if self._event.is_set():
            raise LoopAbortedError("Operation was aborted by user or supervisor.")

    async def wait(self) -> None:
        """Asynchronously waits until the abort signal is set."""
        await self._event.wait()
