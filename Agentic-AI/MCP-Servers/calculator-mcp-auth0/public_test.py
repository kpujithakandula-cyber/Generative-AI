
import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


async def main():
    print("Testing public Calculator MCP tools...")
    print("No Auth0 access token will be provided.\n")

    async with streamable_http_client(
        "http://127.0.0.1:3001/"
    ) as (read_stream, write_stream):

        async with ClientSession(
            read_stream,
            write_stream
        ) as client:

            await client.initialize()

            # Test add
            add_result = await client.call_tool(
                "add",
                {"a": 10, "b": 5}
            )
            print("ADD (10 + 5):")
            print(add_result)

            # Test subtract
            subtract_result = await client.call_tool(
                "subtract",
                {"a": 10, "b": 5}
            )
            print("\nSUBTRACT (10 - 5):")
            print(subtract_result)


if __name__ == "__main__":
    asyncio.run(main())
