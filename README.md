# Cortex Agent

A self-hosted personal AI agent inspired by [OpenClaw](https://github.com/openclaw)'s architecture — written in Python.

## Architecture

```
Channel  →  Gateway  →  LaneQueue  →  AgentRunner  →  LLM Provider
                                            │
                                       SkillLoader
                                      (shell · file · web_search)
                                            │
                                    ContextWindowGuard
                                    SystemPromptBuilder ← workspace/*.md
                                    SessionStore (SQLite)
```

| Component | Role |
|---|---|
| **Gateway** | Single routing hub; owns all sessions |
| **LaneQueue** | Per-session serial queue — prevents race conditions |
| **AgentRunner** | Loads history → calls LLM tool loop → saves result |
| **ModelResolver** | Picks primary LLM, falls back automatically |
| **ContextWindowGuard** | Estimates token usage, summarises before overflow |
| **SystemPromptBuilder** | Assembles system prompt from `workspace/*.md` |
| **SessionStore** | Persists conversation history in SQLite |

## Quick Start

```bash
git clone https://github.com/stiaubuulok-cmd/cortex-agent
cd cortex-agent
pip install -r requirements.txt
cp .env.example .env
# Fill in at least one key in .env
python main.py
```

## Configuration

Edit files in `workspace/` — they are injected into the agent's system prompt on every turn:

| File | Purpose |
|---|---|
| `SOUL.md` | Personality, values, operating principles |
| `IDENTITY.md` | Agent name, version, role |
| `TOOLS.md` | Tool usage conventions |
| `USER.md` | Your profile (name, timezone, preferences) |

## LLM Providers

| Provider | Env var | Default model |
|---|---|---|
| Anthropic Claude | `ANTHROPIC_API_KEY` | `claude-sonnet-4-6` |
| OpenAI | `OPENAI_API_KEY` | `gpt-4o` |

Override with `PRIMARY_MODEL` / `FALLBACK_MODEL` in `.env`.

## Built-in Skills

| Skill | Description |
|---|---|
| `shell` | Execute shell commands |
| `file` | Read / write / list / delete local files |
| `web_search` | Search the web (requires `SERPER_API_KEY`) |

### Adding a Custom Skill

```python
from cortex.skills.base import BaseSkill

class MySkill(BaseSkill):
    name = "my_skill"
    description = "Does something useful."

    def to_tool_schema(self):
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": {"arg": {"type": "string"}},
                "required": ["arg"],
            },
        }

    async def execute(self, arg: str) -> str:
        return f"Result: {arg}"
```

Register it in `main.py`:

```python
gateway._sessions  # or access via runner.skills.register(MySkill())
```

## Commands

| Command | Effect |
|---|---|
| `/clear` | Reset current session history |
| `/exit` | Quit |

## License

MIT
