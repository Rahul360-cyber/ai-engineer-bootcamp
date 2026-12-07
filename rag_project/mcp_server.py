from mcp.server import MCPServer
from agent import search_documents

mcp = MCPServer("RAG documents server")

@mcp.tool()
def search_thesis(query:str) -> str:
    """ search indexed pdf documents and retrieve relevant information"""
    return search_documents(query)

if __name__ == "__main__":
    mcp.run(transport = "stdio")