"""Pretend to be an AI assistant: connect to the MCP server and call its tools."""
import asyncio
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    server = StdioServerParameters(command=sys.executable, args=["src/mcp_server.py"])
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("Tools:", [t.name for t in tools.tools])

            result = await session.call_tool("get_metric_value", {"metric": "revenue", "month": "2018-05"})
            print("\nRevenue May 2018:", result.content[0].text)

            result = await session.call_tool("list_conflicts", {"min_gap_pct": 15})
            print("\nBig conflicts:", result.content[0].text[:500])

            result = await session.call_tool("run_sql", {"query": "DELETE FROM orders"})
            print("\nGuardrail test:", result.content[0].text)


asyncio.run(main())