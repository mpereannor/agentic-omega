from __future__ import annotations

import asyncio
from typing import AsyncGenerator


class EventBroadcaster:
    """Fan-out pub/sub broadcaster: one producer, N SSE consumer clients.

    Each connected SSE client gets its own asyncio.Queue. publish() copies
    every event into all subscriber queues. subscribe() is an async generator
    that yields events until the client disconnects.
    """

    def __init__(self) -> None:
        self._subscribers: list[asyncio.Queue] = []
        self._lock = asyncio.Lock()

    async def publish(self, event: dict) -> None:
        """Broadcast event to all active subscriber queues."""
        async with self._lock:
            dead: list[asyncio.Queue] = []
            for q in self._subscribers:
                try:
                    q.put_nowait(event)
                except asyncio.QueueFull:
                    dead.append(q)
            for q in dead:
                self._subscribers.remove(q)

    async def subscribe(self) -> AsyncGenerator[dict, None]:
        """Yield events as they arrive. Auto-unregisters when generator is closed."""
        q: asyncio.Queue = asyncio.Queue(maxsize=200)
        async with self._lock:
            self._subscribers.append(q)
        try:
            while True:
                event = await q.get()
                if event is None:
                    break
                yield event
        finally:
            async with self._lock:
                if q in self._subscribers:
                    self._subscribers.remove(q)

    @property
    def subscriber_count(self) -> int:
        return len(self._subscribers)


_broadcaster: EventBroadcaster | None = None


def get_broadcaster() -> EventBroadcaster:
    """Return the module-level singleton broadcaster."""
    global _broadcaster
    if _broadcaster is None:
        _broadcaster = EventBroadcaster()
    return _broadcaster
