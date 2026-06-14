from cortex.cron import scheduler as cron_sched
from cortex.cron.store import get_cron_store
from cortex.skills.base import BaseSkill

_SCHEDULE_HELP = (
    "5-field cron expression ('30 8 * * 1-5' = weekdays 08:30) "
    "or shorthand: @hourly, @daily, @weekly, @monthly"
)


class CronAddSkill(BaseSkill):
    name = "cron_add"
    description = "Schedule a recurring task — the agent will run a prompt on a cron schedule."

    def to_tool_schema(self):
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": {
                    "name":     {"type": "string", "description": "Unique job name (snake_case)"},
                    "schedule": {"type": "string", "description": _SCHEDULE_HELP},
                    "prompt":   {"type": "string", "description": "The prompt the agent will run"},
                },
                "required": ["name", "schedule", "prompt"],
            },
        }

    async def execute(self, name: str, schedule: str, prompt: str) -> str:
        try:
            cron_sched.add_cron(name, schedule, prompt)
        except ValueError as exc:
            return f"Invalid schedule: {exc}"
        return f"Cron job '{name}' scheduled ({schedule}): {prompt[:60]}"


class CronListSkill(BaseSkill):
    name = "cron_list"
    description = "List all scheduled cron jobs."

    def to_tool_schema(self):
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {"type": "object", "properties": {}, "required": []},
        }

    async def execute(self) -> str:
        jobs = get_cron_store().list_all()
        if not jobs:
            return "No cron jobs scheduled."
        lines = [
            f"[{'ON' if j['enabled'] else 'OFF'}] {j['name']} | {j['schedule']} | "
            f"last: {j['last_run'] or 'never'} | {j['prompt'][:50]}"
            for j in jobs
        ]
        return "\n".join(lines)


class CronRemoveSkill(BaseSkill):
    name = "cron_remove"
    description = "Remove a scheduled cron job by name."

    def to_tool_schema(self):
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Job name to remove"},
                },
                "required": ["name"],
            },
        }

    async def execute(self, name: str) -> str:
        if cron_sched.remove_cron(name):
            return f"Cron job '{name}' removed."
        return f"No cron job named '{name}' found."
