import asyncio
import subprocess

from cortex.skills.base import BaseSkill


class ShellSkill(BaseSkill):
    name = "shell"
    description = "Execute a shell command and return stdout/stderr."

    def to_tool_schema(self):
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Shell command to run"},
                    "timeout": {"type": "integer", "description": "Timeout seconds (default 30)"},
                },
                "required": ["command"],
            },
        }

    async def execute(self, command: str, timeout: int = 30) -> str:
        loop = asyncio.get_event_loop()
        try:
            result = await asyncio.wait_for(
                loop.run_in_executor(
                    None,
                    lambda: subprocess.run(
                        command, shell=True, capture_output=True, text=True, timeout=timeout
                    ),
                ),
                timeout=timeout + 2,
            )
            out = result.stdout.strip()
            err = result.stderr.strip()
            if err and not out:
                return f"STDERR:\n{err}"
            if err:
                return f"STDOUT:\n{out}\nSTDERR:\n{err}"
            return out or "(no output)"
        except asyncio.TimeoutError:
            return f"Timed out after {timeout}s"
        except Exception as exc:
            return f"Error: {exc}"
