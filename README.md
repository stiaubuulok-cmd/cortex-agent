# Cortex Agent

A self-hosted personal AI agent combining [OpenClaw](https://github.com/openclaw)'s architecture with [Hermes Agent](https://hermes-agent.nousresearch.com)'s five pillars — written in Python.

## Architecture

```
Channel  →  Gateway  →  LaneQueue  →  AgentRunner  →  LLM Provider
                                            │
                              ┌─────────────┴──────────────┐
                         SkillLoader               CronScheduler (APScheduler)
                      (12 built-in skills)          (background cron jobs)
                              │
                  ┌───────────┼───────────┐
           MemoryStore    SessionStore   MemoryManager
           (FTS5 SQLite)  (history DB)  (MEMORY.md · USER.md)
                              │
                   SystemPromptBuilder ← workspace/*.md
                   ContextWindowGuard
```

## Hermes Five Pillars

| Pillar | Implementation |
|---|---|
| **Memory** | Three layers: MEMORY.md (working) · USER.md (user profile) · FTS5 SQLite (long-term recall) |
| **Skills** | 12 built-in skills + dynamic custom skill loading from `cortex/skills/custom/` |
| **Soul** | `workspace/SOUL.md` — personality, planning protocol, memory protocol |
| **Crons** | APScheduler-backed recurring tasks; stored in SQLite, managed via `cron_*` skills |
| **Self-Improvement** | `write_skill` — agent writes new Python skills after complex tasks; auto-loaded next turn |

## OpenClaw Pillars

| Pillar | Implementation |
|---|---|
| **Gateway** | Single routing hub; owns all sessions |
| **LaneQueue** | Per-session serial queue — prevents race conditions |
| **Agent Runtime** | `AgentRunner` + `ModelResolver` (primary/fallback LLM) |
| **Context Window Guard** | Estimates tokens, summarises before overflow |
| **Workspace Config** | `workspace/*.md` injected into system prompt every turn |

## Quick Start

```bash
git clone https://github.com/stiaubuulok-cmd/cortex-agent
cd cortex-agent
pip install -r requirements.txt
cp .env.example .env
# Fill in ANTHROPIC_API_KEY (or OPENAI_API_KEY)
python main.py
```

## Configuration

Edit files in `workspace/` — all injected into the system prompt on every turn:

| File | Layer | Purpose |
|---|---|---|
| `SOUL.md` | Soul | Personality, planning protocol, memory protocol |
| `IDENTITY.md` | Soul | Agent name and role |
| `TOOLS.md` | Skills | Tool usage conventions |
| `USER.md` | Memory L2 | Long-term user profile (updated by `user_memory` skill) |
| `MEMORY.md` | Memory L1 | Working memory (updated by `memory_note` skill) |

## LLM Providers

| Provider | Env var | Default model |
|---|---|---|
| Anthropic Claude | `ANTHROPIC_API_KEY` | `claude-sonnet-4-6` |
| OpenAI | `OPENAI_API_KEY` | `gpt-4o` |

Override with `PRIMARY_MODEL` / `FALLBACK_MODEL` in `.env`.

## Built-in Skills

### Core
| Skill | Description |
|---|---|
| `shell` | Execute shell commands |
| `file` | Read / write / list / delete local files |
| `web_search` | Search the web (requires `SERPER_API_KEY`) |

### Memory (Hermes)
| Skill | Layer | Description |
|---|---|---|
| `memory_note` | L1 MEMORY.md | Append timestamped note to working memory |
| `user_memory` | L2 USER.md | Persist a fact about the user |
| `memory_save` | L3 FTS5 store | Save insight/summary to long-term memory |
| `memory_recall` | L3 FTS5 store | Full-text search across all past memories |

### Self-Improvement (Hermes)
| Skill | Description |
|---|---|
| `write_skill` | Write a new Python skill to `cortex/skills/custom/`; auto-loaded next turn |
| `skill_manage` | List or delete custom skills |

### Crons (Hermes)
| Skill | Description |
|---|---|
| `cron_add` | Schedule a recurring prompt (`@daily`, `0 9 * * 1-5`, etc.) |
| `cron_list` | List all scheduled jobs |
| `cron_remove` | Remove a job by name |

## Self-Written Skills

The agent can write its own skills using `write_skill`. Drop any `BaseSkill` subclass into `cortex/skills/custom/` — it loads automatically:

```python
# cortex/skills/custom/my_skill.py
from cortex.skills.base import BaseSkill

class MySkill(BaseSkill):
    name = "my_skill"
    description = "Does something useful."

    def to_tool_schema(self):
        return {
            "name": self.name, "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": {"arg": {"type": "string"}},
                "required": ["arg"],
            },
        }

    async def execute(self, arg: str) -> str:
        return f"Result: {arg}"
```

## Commands

| Command | Effect |
|---|---|
| `/clear` | Reset current session history |
| `/exit` | Quit |

## License

MIT
