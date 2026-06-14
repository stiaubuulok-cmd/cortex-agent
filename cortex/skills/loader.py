from typing import Dict

from cortex.skills.base import BaseSkill
from cortex.skills.file_skill import FileSkill
from cortex.skills.shell_skill import ShellSkill
from cortex.skills.web_skill import WebSearchSkill


class SkillLoader:
    """Maintains the skill registry; custom skills can be registered at runtime."""

    def __init__(self):
        self._registry: Dict[str, BaseSkill] = {}
        for cls in [ShellSkill, FileSkill, WebSearchSkill]:
            skill = cls()
            self._registry[skill.name] = skill

    def register(self, skill: BaseSkill):
        self._registry[skill.name] = skill

    def get(self, name: str) -> BaseSkill:
        return self._registry.get(name)

    def all_schemas(self) -> list:
        return [s.to_tool_schema() for s in self._registry.values()]

    async def execute(self, name: str, **kwargs) -> str:
        skill = self.get(name)
        if not skill:
            return f"Unknown skill: '{name}'"
        return await skill.execute(**kwargs)
