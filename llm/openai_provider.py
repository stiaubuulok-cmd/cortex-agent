import json
import os
from typing import Callable, Dict, List, Optional

from openai import AsyncOpenAI

from llm.base import BaseLLMProvider


def _to_oai_tools(schemas: list) -> list:
    result = []
    for s in schemas:
        result.append(
            {
                "type": "function",
                "function": {
                    "name": s["name"],
                    "description": s.get("description", ""),
                    "parameters": s.get("input_schema", {"type": "object", "properties": {}}),
                },
            }
        )
    return result


class OpenAIProvider(BaseLLMProvider):
    def __init__(self, model: str = "gpt-4o"):
        self.model = model
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    async def complete(self, messages: List[Dict], system: Optional[str] = None) -> str:
        all_msgs = []
        if system:
            all_msgs.append({"role": "system", "content": system})
        all_msgs.extend(messages)
        response = await self.client.chat.completions.create(model=self.model, messages=all_msgs)
        return response.choices[0].message.content or ""

    async def run_with_tools(
        self,
        messages: List[Dict],
        system: str,
        tool_schemas: list,
        tool_executor: Callable,
        max_tool_turns: int = 10,
    ) -> str:
        all_msgs = [{"role": "system", "content": system}] + list(messages)
        oai_tools = _to_oai_tools(tool_schemas) if tool_schemas else None

        for _ in range(max_tool_turns):
            kwargs = {"model": self.model, "messages": all_msgs}
            if oai_tools:
                kwargs["tools"] = oai_tools

            response = await self.client.chat.completions.create(**kwargs)
            msg = response.choices[0].message
            finish = response.choices[0].finish_reason

            # Persist assistant message as dict
            assistant_dict: Dict = {"role": "assistant", "content": msg.content}
            if msg.tool_calls:
                assistant_dict["tool_calls"] = [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                    }
                    for tc in msg.tool_calls
                ]
            all_msgs.append(assistant_dict)

            if finish != "tool_calls" or not msg.tool_calls:
                return msg.content or ""

            for tc in msg.tool_calls:
                output = await tool_executor(tc.function.name, **json.loads(tc.function.arguments))
                all_msgs.append({"role": "tool", "tool_call_id": tc.id, "content": str(output)})

        return "Maximum tool iterations reached."
