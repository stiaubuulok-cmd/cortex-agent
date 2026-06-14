from abc import ABC, abstractmethod
from typing import Awaitable, Callable


class BaseChannel(ABC):
    channel_id: str = ""

    def __init__(self):
        self.on_message: Callable[[str, str, Callable], Awaitable] = None

    @abstractmethod
    async def listen(self):
        ...
