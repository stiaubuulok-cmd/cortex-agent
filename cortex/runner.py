from cortex.context_guard import ContextWindowGuard
from cortex.model_resolver import ModelResolver
from cortex.prompt_builder import SystemPromptBuilder
from cortex.session import SessionStore
from cortex.skills.loader import SkillLoader

_MAX_TOOL_TURNS = 10


class AgentRunner:
    """Drives one agent session: loads history, calls the LLM tool loop, saves result."""

    def __init__(self, session_id: str, session_store: SessionStore):
        self.session_id = session_id
        self.session_store = session_store
        self.resolver = ModelResolver()
        self.skills = SkillLoader()
        self.prompt_builder = SystemPromptBuilder()

    async def run(self, user_input: str) -> str:
        provider = self.resolver.get()
        guard = ContextWindowGuard(self.resolver.active_model)

        system = self.prompt_builder.build(
            extra_tools=[
                {"name": s["name"], "description": s.get("description", "")}
                for s in self.skills.all_schemas()
            ]
        )

        history = self.session_store.load(self.session_id)
        if guard.needs_compression(history):
            history = await guard.compress(history, provider)

        messages = history + [{"role": "user", "content": user_input}]
        self.session_store.append(self.session_id, "user", user_input)

        try:
            response = await provider.run_with_tools(
                messages=messages,
                system=system,
                tool_schemas=self.skills.all_schemas(),
                tool_executor=self.skills.execute,
                max_tool_turns=_MAX_TOOL_TURNS,
            )
        except Exception as exc:
            response = f"[Agent error: {exc}]"

        self.session_store.append(self.session_id, "assistant", response)
        return response
