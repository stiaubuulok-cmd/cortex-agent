import os

import aiohttp

from cortex.skills.base import BaseSkill

_SERPER_URL = "https://google.serper.dev/search"


class WebSearchSkill(BaseSkill):
    name = "web_search"
    description = "Search the web and return top results (requires SERPER_API_KEY)."

    def to_tool_schema(self):
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": {
                    "query":       {"type": "string", "description": "Search query"},
                    "num_results": {"type": "integer", "description": "Number of results (default 5)"},
                },
                "required": ["query"],
            },
        }

    async def execute(self, query: str, num_results: int = 5) -> str:
        api_key = os.getenv("SERPER_API_KEY")
        if not api_key:
            return "Web search disabled: set SERPER_API_KEY in .env"

        async with aiohttp.ClientSession() as session:
            async with session.post(
                _SERPER_URL,
                json={"q": query, "num": num_results},
                headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
            ) as resp:
                data = await resp.json()

        results = data.get("organic", [])[:num_results]
        if not results:
            return "No results found."

        lines = [
            f"**{r.get('title', '')}**\n{r.get('snippet', '')}\n{r.get('link', '')}"
            for r in results
        ]
        return "\n\n".join(lines)
