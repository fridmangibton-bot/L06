"""End-to-end test: start the MCP server over stdio, list its tools, call list_events."""

import asyncio
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PARAMS = StdioServerParameters(
    command="uv",
    args=["run", "server.py"],
    env={**os.environ, "GOOGLE_PRIVATE_DIR": r"C:\my-private"},
)


async def main() -> None:
    async with stdio_client(PARAMS) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print(f"Server exposes {len(tools.tools)} tools:")
            for t in tools.tools:
                print(f"  - {t.name}")

            print("\nCalling list_events(days_ahead=1)...")
            result = await session.call_tool("list_events", {"days_ahead": 1})
            if result.isError:
                print("ERROR:", result.content[0].text)
                sys.exit(1)
            for item in result.content:
                print(item.text)


if __name__ == "__main__":
    asyncio.run(main())
