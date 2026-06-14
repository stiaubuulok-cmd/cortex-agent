import asyncio
import sys

from dotenv import load_dotenv

load_dotenv()

from channels.cli_channel import CLIChannel
from cortex.gateway import Gateway


def main():
    channel = sys.argv[1] if len(sys.argv) > 1 else "cli"

    gateway = Gateway()

    if channel == "cli":
        gateway.register_channel(CLIChannel())
    else:
        print(f"Unknown channel: '{channel}'. Available: cli")
        sys.exit(1)

    asyncio.run(gateway.start())


if __name__ == "__main__":
    main()
