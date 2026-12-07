import asyncio
from unittest.mock import patch

from mcp import Client
from mcp.types import TextContent
from mcp_server import mcp


def test_mcp_tool_execution():

    async def run_test():
        async with Client(mcp) as client:
            result = await client.call_tool(
                "search_thesis",
                {"query": "hyperspectral architecture"}
            )

            assert not result.is_error

            texts = [
                block.text
                for block in result.content
                if isinstance(block, TextContent)
            ]

            assert any("ViT" in text for text in texts)

    with patch("mcp_server.search_documents") as mock_search:
        mock_search.return_value = (
            "The model uses a spectral compressor and ViT."
        )

        asyncio.run(run_test())

        mock_search.assert_called_once_with(
            "hyperspectral architecture"
        )