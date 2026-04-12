"""MCP resources registration (list/read by URI)."""

from __future__ import annotations

import pytest
from mcp.server.fastmcp import FastMCP

from focalboard_mcp_server.client import FocalboardClient
from focalboard_mcp_server.config import Settings
from focalboard_mcp_server.resources import register_resources


@pytest.fixture
def mcp_with_resources() -> FastMCP:
    settings = Settings(base_url="http://example.com", token="test-token")
    client = FocalboardClient(settings)
    mcp = FastMCP("focalboard-test")
    register_resources(mcp, client)
    return mcp


@pytest.mark.asyncio
async def test_list_resources_includes_cards_uri(mcp_with_resources: FastMCP) -> None:
    resources = await mcp_with_resources.list_resources()
    uris = {str(r.uri) for r in resources}
    assert "focalboard://teams" in uris
    assert "focalboard://cards" in uris


@pytest.mark.asyncio
async def test_list_resource_templates_includes_board_cards(mcp_with_resources: FastMCP) -> None:
    templates = await mcp_with_resources.list_resource_templates()
    uris = {t.uriTemplate for t in templates}
    assert "focalboard://teams/{team_id}/boards" in uris
    assert "focalboard://boards/{board_id}/cards" in uris
