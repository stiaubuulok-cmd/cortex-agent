import os
from typing import List, Dict

_WORKSPACE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "workspace")
_FILES = ["SOUL.md", "IDENTITY.md", "TOOLS.md", "USER.md", "MEMORY.md"]


class SystemPromptBuilder:
    """Assembles the system prompt from workspace markdown files — mirrors OpenClaw's
    SOUL / IDENTITY / TOOLS / USER workspace pattern."""

    def build(self, extra_tools: List[Dict] = None) -> str:
        sections = []
        for fname in _FILES:
            path = os.path.join(_WORKSPACE, fname)
            if os.path.exists(path):
                text = open(path, encoding="utf-8").read().strip()
                if text:
                    sections.append(f"## {fname.removesuffix('.md')}\n\n{text}")

        if extra_tools:
            lines = [f"- **{t['name']}**: {t['description']}" for t in extra_tools]
            sections.append("## Available Skills\n\n" + "\n".join(lines))

        return "\n\n---\n\n".join(sections)
