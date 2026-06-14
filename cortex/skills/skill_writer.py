import importlib.util
import os
from typing import List

from cortex.skills.base import BaseSkill

_CUSTOM_DIR = os.path.join(os.path.dirname(__file__), "custom")

_BLOCKED = [
    "__import__('os').system",
    "eval(",
    "exec(",
    "subprocess.Popen(",
    "os.system(",
    "shutil.rmtree(",
]


class WriteSkillSkill(BaseSkill):
    """Hermes self-improvement pillar — writes a new reusable Python skill to disk."""

    name = "write_skill"
    description = (
        "Write a new reusable Python skill for future use. "
        "Use after completing a complex task to save the workflow as a skill."
    )

    def to_tool_schema(self):
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": {
                    "skill_name": {
                        "type": "string",
                        "description": "Snake_case identifier (e.g. 'pdf_reader')",
                    },
                    "skill_description": {
                        "type": "string",
                        "description": "One-line description of what the skill does",
                    },
                    "code": {
                        "type": "string",
                        "description": (
                            "Complete Python source. Must subclass BaseSkill "
                            "with `name`, `description`, `to_tool_schema()`, and `execute()`."
                        ),
                    },
                },
                "required": ["skill_name", "skill_description", "code"],
            },
        }

    async def execute(self, skill_name: str, skill_description: str, code: str) -> str:
        for pattern in _BLOCKED:
            if pattern in code:
                return f"Rejected: unsafe pattern '{pattern}' detected in code."

        os.makedirs(_CUSTOM_DIR, exist_ok=True)
        path = os.path.join(_CUSTOM_DIR, f"{skill_name}.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(code)

        return (
            f"Skill '{skill_name}' written to {path}. "
            "It will be available automatically on the next turn."
        )


class SkillManageSkill(BaseSkill):
    """List or delete custom self-written skills."""

    name = "skill_manage"
    description = "List or delete custom skills written by the agent."

    def to_tool_schema(self):
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["list", "delete"],
                        "description": "'list' to see skills, 'delete' to remove one",
                    },
                    "skill_name": {
                        "type": "string",
                        "description": "Required for 'delete'",
                    },
                },
                "required": ["action"],
            },
        }

    async def execute(self, action: str, skill_name: str = "") -> str:
        if not os.path.exists(_CUSTOM_DIR):
            return "No custom skills found."

        if action == "list":
            files = [f[:-3] for f in os.listdir(_CUSTOM_DIR) if f.endswith(".py") and not f.startswith("_")]
            return "\n".join(files) if files else "No custom skills."

        if action == "delete":
            path = os.path.join(_CUSTOM_DIR, f"{skill_name}.py")
            if not os.path.exists(path):
                return f"Skill '{skill_name}' not found."
            os.remove(path)
            return f"Skill '{skill_name}' deleted."

        return f"Unknown action: {action}"
