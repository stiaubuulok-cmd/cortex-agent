import asyncio
from typing import Callable, Dict


class LaneQueue:
    """Per-session serial execution — prevents race conditions when a user sends
    multiple messages before the agent finishes the previous turn."""

    def __init__(self):
        self._queues: Dict[str, asyncio.Queue] = {}
        self._workers: Dict[str, asyncio.Task] = {}

    def _ensure_lane(self, lane_id: str):
        if lane_id not in self._queues:
            self._queues[lane_id] = asyncio.Queue()
            self._workers[lane_id] = asyncio.create_task(self._worker(lane_id))

    async def _worker(self, lane_id: str):
        queue = self._queues[lane_id]
        while True:
            coro = await queue.get()
            try:
                await coro
            except Exception as exc:
                print(f"[LaneQueue:{lane_id}] {exc}")
            finally:
                queue.task_done()

    async def enqueue(self, lane_id: str, coro_fn: Callable, *args, **kwargs):
        self._ensure_lane(lane_id)
        await self._queues[lane_id].put(coro_fn(*args, **kwargs))
