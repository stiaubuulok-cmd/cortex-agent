from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseSkill(ABC):
    name: str = ""
    description: str = ""

    @abstractmethod
    async def execute(self, **kwargs) -> str:
        ...

    @abstractmethod
    def to_tool_schema(self) -> Dict[str, Any]:
        """Return an Anthropic-compatible tool schema dict."""
        ...
