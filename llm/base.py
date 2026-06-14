from abc import ABC, abstractmethod
from typing import Callable, List, Dict, Optional


class BaseLLMProvider(ABC):
    model: str = ""

    @abstractmethod
    async def complete(self, messages: List[Dict], system: Optional[str] = None) -> str:
        """Single-turn completion with no tools."""
        ...

    @abstractmethod
    async def run_with_tools(
        self,
        messages: List[Dict],
        system: str,
        tool_schemas: list,
        tool_executor: Callable,
        max_tool_turns: int = 10,
    ) -> str:
        """Runs the full tool-use loop and returns the final text response."""
        ...
