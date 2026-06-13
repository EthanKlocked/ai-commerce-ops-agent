
from __future__ import annotations

from commerce_ops_agent import mcp_tools


def create_mcp_server():
    """Create an MCP server when the optional SDK is installed.

    The core tool functions remain directly importable and tested so the FastAPI demo does not depend on an MCP client.
    """
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as exc:  # pragma: no cover - optional integration path
        raise RuntimeError("Install optional dependency with `uv sync --extra mcp` to run the MCP server") from exc

    server = FastMCP("ai-commerce-ops-agent")
    server.tool()(mcp_tools.get_customer_profile)
    server.tool()(mcp_tools.search_orders)
    server.tool()(mcp_tools.get_refund_history)
    server.tool()(mcp_tools.query_related_graph)
    server.tool()(mcp_tools.search_runbook)
    server.tool()(mcp_tools.create_operator_recommendation)
    return server


def main():  # pragma: no cover - CLI integration
    create_mcp_server().run()


if __name__ == "__main__":
    main()
