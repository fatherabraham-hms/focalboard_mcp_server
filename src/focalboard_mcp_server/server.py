from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from focalboard_mcp_server.client import FocalboardClient
from focalboard_mcp_server.config import get_settings
from focalboard_mcp_server.resources import register_resources
from focalboard_mcp_server.tools import register_tools


def run() -> None:
    settings = get_settings()
    client = FocalboardClient(settings)
    mcp = FastMCP("focalboard")
    register_tools(mcp, client)
    register_resources(mcp, client)
    mcp.run(transport="stdio")
