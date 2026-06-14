import asyncio
import sys

from dotenv import load_dotenv

load_dotenv()

from channels.cli_channel import CLIChannel
from cortex.cron import scheduler as cron_sched
from cortex.gateway import Gateway


async def _run(channel_name: str):
    gateway = Gateway()

    if channel_name == "cli":
        gateway.register_channel(CLIChannel())
    else:
        print(f"Unknown channel: '{channel_name}'. Available: cli")
        sys.exit(1)

    # Start Hermes cron scheduler in the background
    cron_sched.start()

    await gateway.start()


def main():
    channel = sys.argv[1] if len(sys.argv) > 1 else "cli"
    asyncio.run(_run(channel))


if __name__ == "__main__":
    main()
