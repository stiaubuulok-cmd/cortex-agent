import asyncio

from channels.base import BaseChannel

BANNER = """
╔══════════════════════════════════════╗
║        Cortex Agent  v1.0.0          ║
╚══════════════════════════════════════╝
Commands: /clear  /exit
"""


class CLIChannel(BaseChannel):
    channel_id = "cli"

    async def listen(self):
        loop = asyncio.get_event_loop()
        session_id = "cli-default"
        print(BANNER)

        while True:
            try:
                user_input = await loop.run_in_executor(
                    None, lambda: input("You: ").strip()
                )
            except (EOFError, KeyboardInterrupt):
                print("\nGoodbye.")
                break

            if not user_input:
                continue

            if user_input == "/exit":
                print("Goodbye.")
                break

            await self.on_message(session_id, user_input, self._reply)
            print()

    @staticmethod
    async def _reply(text: str):
        print(f"Cortex: {text}")
