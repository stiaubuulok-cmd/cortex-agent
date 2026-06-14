import importlib.util
import os
from typing import Dict

from cortex.skills.base import BaseSkill
from cortex.skills.file_skill import FileSkill
from cortex.skills.cron_skill import CronAddSkill, CronListSkill, CronRemoveSkill
from cortex.skills.memory_skill import (
    MemoryNoteSkill,
    MemoryRecallSkill,
    MemorySaveSkill,
    UserMemorySkill,
)
from cortex.skills.shell_skill import ShellSkill
from cortex.skills.skill_writer import SkillManageSkill, WriteSkillSkill
from cortex.skills.web_skill import WebSearchSkill

_CUSTOM_DIR = os.path.join(os.path.dirname(__file__), "custom")

_BUILTINS = [
    ShellSkill,
    FileSkill,
    WebSearchSkill,
    MemoryRecallSkill,
    MemorySaveSkill,
    MemoryNoteSkill,
    UserMemorySkill,
    WriteSkillSkill,
    SkillManageSkill,
    CronAddSkill,
    CronListSkill,
    CronRemoveSkill,
]


class SkillLoader:
    """Maintains the skill registry. Builtins + Hermes-style self-written custom skills."""

    def __init__(self):
        self._registry: Dict[str, BaseSkill] = {}
        for cls in _BUILTINS:
            skill = cls()
            self._registry[skill.name] = skill
        self._load_custom()

    def _load_custom(self):
        """Dynamically import any .py files from cortex/skills/custom/ — Hermes self-improvement."""
        if not os.path.exists(_CUSTOM_DIR):
            return
        for fname in os.listdir(_CUSTOM_DIR):
            if not fname.endswith(".py") or fname.startswith("_"):
                continue
            path = os.path.join(_CUSTOM_DIR, fname)
            try:
                spec = importlib.util.spec_from_file_location(fname[:-3], path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                for attr in dir(module):
                    obj = getattr(module, attr)
                    if (
                        isinstance(obj, type)
                        and issubclass(obj, BaseSkill)
                        and obj is not BaseSkill
                    ):
                        skill = obj()
                        self._registry[skill.name] = skill
            except Exception as exc:
                print(f"[SkillLoader] Failed to load custom skill '{fname}': {exc}")

    def reload_custom(self):
        """Re-scan the custom directory — called after write_skill writes a new file."""
        self._load_custom()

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
        result = await skill.execute(**kwargs)
        if name == "write_skill":
            self.reload_custom()
        return result
