import asyncio
from mcp import Client
from mcp_server import mcp
from mcp.types import TextContent

async def main():
    async with Client(mcp) as client:
        tools = await client.list_tools()
        print("available:",[tool.name for tool in tools.tools])

        result = await client.call_tool("search_thesis",{"query": "what architecture did my thesis use?"})
        if result.is_error:
            print("tool execution failed:",result.content)
            return
        
        for block in result.content:
            if isinstance(block, TextContent):
                print("retrieved:",block.text)

if __name__ == "__main__":
    asyncio.run(main())