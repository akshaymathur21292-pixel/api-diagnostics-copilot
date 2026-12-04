from pathlib import Path
import sys
import os

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


SERVER_PATH = Path(__file__).parent / "mcp_server.py"


def get_server_parameters():

    required_env = [
        "PAYMENTS_API_KEY",
        "PAYMENTS_API_URL",
        "APP_DATA_DIR",
        "HF_HOME"
    ]

    server_env = {
        name: os.environ[name]
        for name in required_env
        if name in os.environ
    }

    return StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)],
        env=server_env
    )


async def test_connection():

    server_params = get_server_parameters()

    async with stdio_client(server_params) as (
        read_stream,
        write_stream
    ):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            await session.initialize()

            tools = await session.list_tools()

            print("\nAvailable MCP tools:")

            for tool in tools.tools:
                print(f"\nName: {tool.name}")
                print(f"Description: {tool.description}")
                print(f"Schema: {tool.inputSchema}")

            result = await session.call_tool(
                "search_payments",
                arguments={"limit": 3}
            )

            print("\nTool execution result:")

            print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    import asyncio

    asyncio.run(test_connection())