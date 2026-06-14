import asyncio
from typing import Callable, Dict, List

from channels.base import BaseChannel
from cortex.lane_queue import LaneQueue
from cortex.runner import AgentRunner
from cortex.session import SessionStore


class Gateway:
    """Central hub — the single source of truth for sessions and routing.
    Every inbound message passes through here before reaching an AgentRunner."""

    def __init__(self):
        self._channels: List[BaseChannel] = []
        self._sessions: Dict[str, AgentRunner] = {}
        self._store = SessionStore()
        self._queue = LaneQueue()

    def register_channel(self, channel: BaseChannel):
        channel.on_message = self._handle
        self._channels.append(channel)

    async def _handle(self, session_id: str, text: str, reply: Callable):
        if text.strip() == "/clear":
            self._store.clear(session_id)
            self._sessions.pop(session_id, None)
            await reply("Session cleared.")
            return

        await self._queue.enqueue(session_id, self._dispatch, session_id, text, reply)

    async def _dispatch(self, session_id: str, text: str, reply: Callable):
        if session_id not in self._sessions:
            self._sessions[session_id] = AgentRunner(session_id, self._store)
        response = await self._sessions[session_id].run(text)
        await reply(response)

    async def start(self):
        await asyncio.gather(*[ch.listen() for ch in self._channels])
