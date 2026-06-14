import os

import aiofiles

from cortex.skills.base import BaseSkill


class FileSkill(BaseSkill):
    name = "file"
    description = "Read, write, list, or delete local files."

    def to_tool_schema(self):
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": {
                    "action":  {"type": "string", "enum": ["read", "write", "list", "delete"]},
                    "path":    {"type": "string", "description": "File or directory path"},
                    "content": {"type": "string", "description": "Content to write (write only)"},
                },
                "required": ["action", "path"],
            },
        }

    async def execute(self, action: str, path: str, content: str = "") -> str:
        try:
            if action == "read":
                async with aiofiles.open(path, encoding="utf-8") as f:
                    return await f.read()
            elif action == "write":
                parent = os.path.dirname(path)
                if parent:
                    os.makedirs(parent, exist_ok=True)
                async with aiofiles.open(path, "w", encoding="utf-8") as f:
                    await f.write(content)
                return f"Written {len(content)} chars to {path}"
            elif action == "list":
                entries = os.listdir(path)
                return "\n".join(entries) if entries else "(empty)"
            elif action == "delete":
                os.remove(path)
                return f"Deleted {path}"
            else:
                return f"Unknown action: {action}"
        except Exception as exc:
            return f"Error: {exc}"
