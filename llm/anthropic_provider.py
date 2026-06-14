import os
from typing import Callable, Dict, List, Optional

from anthropic import AsyncAnthropic

from llm.base import BaseLLMProvider


class AnthropicProvider(BaseLLMProvider):
    def __init__(self, model: str = "claude-sonnet-4-6"):
        self.model = model
        self.client = AsyncAnthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    async def complete(self, messages: List[Dict], system: Optional[str] = None) -> str:
        kwargs = {"model": self.model, "max_tokens": 4096, "messages": messages}
        if system:
            kwargs["system"] = system
        response = await self.client.messages.create(**kwargs)
        return response.content[0].text

    async def run_with_tools(
        self,
        messages: List[Dict],
        system: str,
        tool_schemas: list,
        tool_executor: Callable,
        max_tool_turns: int = 10,
    ) -> str:
        msgs = list(messages)

        for _ in range(max_tool_turns):
            kwargs = {
                "model": self.model,
                "max_tokens": 4096,
                "system": system,
                "messages": msgs,
            }
            if tool_schemas:
                kwargs["tools"] = tool_schemas

            response = await self.client.messages.create(**kwargs)

            if response.stop_reason != "tool_use":
                texts = [b.text for b in response.content if b.type == "text"]
                return "\n".join(texts)

            # Serialize content blocks to dicts (SDK objects are not JSON-serialisable)
            assistant_content = []
            tool_calls = []
            for block in response.content:
                if block.type == "text":
                    assistant_content.append({"type": "text", "text": block.text})
                elif block.type == "tool_use":
                    assistant_content.append(
                        {"type": "tool_use", "id": block.id, "name": block.name, "input": block.input}
                    )
                    tool_calls.append(block)

            msgs.append({"role": "assistant", "content": assistant_content})

            tool_results = []
            for tc in tool_calls:
                output = await tool_executor(tc.name, **tc.input)
                tool_results.append(
                    {"type": "tool_result", "tool_use_id": tc.id, "content": str(output)}
                )

            msgs.append({"role": "user", "content": tool_results})

        return "Maximum tool iterations reached."
