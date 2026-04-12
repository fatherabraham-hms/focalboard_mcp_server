"""Register MCP resources (list/read by URI) alongside tools."""

from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from focalboard_mcp_server.client import FocalboardClient


def register_resources(mcp: FastMCP, client: FocalboardClient) -> None:
    """Expose stable focalboard:// URIs for hosts that use resources/list and resources/read."""

    @mcp.resource(
        "focalboard://teams",
        name="Focalboard teams",
        title="Teams",
        description="GET /api/v2/teams — teams for the current session.",
        mime_type="application/json",
    )
    async def resource_teams() -> str:
        return await client.v2("GET", "/teams")

    @mcp.resource(
        "focalboard://cards",
        name="Focalboard cards",
        title="Cards index",
        description=(
            "How to read cards: use focalboard://boards/{board_id}/cards, "
            "or the focalboard_get_cards tool. Cards are always scoped to a board."
        ),
        mime_type="application/json",
    )
    async def resource_cards_index() -> str:
        return json.dumps(
            {
                "message": "Cards are listed per board. Use resources/read with the URI below.",
                "read_cards_uri_template": "focalboard://boards/{board_id}/cards",
                "related_uris": {
                    "teams": "focalboard://teams",
                    "team_boards": "focalboard://teams/{team_id}/boards",
                },
            },
            indent=2,
        )

    @mcp.resource(
        "focalboard://teams/{team_id}/boards",
        name="Focalboard team boards",
        title="Boards in a team",
        description="GET /api/v2/teams/{team_id}/boards",
        mime_type="application/json",
    )
    async def resource_team_boards(team_id: str) -> str:
        return await client.v2("GET", f"/teams/{team_id}/boards")

    @mcp.resource(
        "focalboard://boards/{board_id}/cards",
        name="Focalboard board cards",
        title="Cards on a board",
        description="GET /api/v2/boards/{board_id}/cards (default pagination). Use focalboard_get_cards for page/per_page.",
        mime_type="application/json",
    )
    async def resource_board_cards(board_id: str) -> str:
        return await client.v2("GET", f"/boards/{board_id}/cards")
