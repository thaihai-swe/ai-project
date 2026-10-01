"""Steering queue for injecting guidance at step boundaries."""

import threading
from collections import deque


class SteeringQueue:
    """Thread-safe FIFO queue for delivering steering guidance at step boundaries."""

    def __init__(self) -> None:
        self._queue: deque[str] = deque()
        self._lock = threading.Lock()

    def put(self, guidance: str) -> None:
        """Enqueues guidance to be injected at the immediate next turn boundary."""
        with self._lock:
            self._queue.append(guidance)

    def drain(self) -> list[str]:
        """Atomically drains all pending steering guidance messages in FIFO order."""
        with self._lock:
            items = list(self._queue)
            self._queue.clear()
            return items

    def is_empty(self) -> bool:
        """Returns True if no guidance messages are currently queued."""
        with self._lock:
            return len(self._queue) == 0
