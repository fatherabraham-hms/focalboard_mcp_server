"""Register all Focalboard API tools on a FastMCP instance."""

from __future__ import annotations

import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from focalboard_mcp_server.card_status import list_cards_by_status_label
from focalboard_mcp_server.client import FocalboardClient


def _q(**kwargs: Any) -> dict[str, Any]:
    return {k: v for k, v in kwargs.items() if v is not None}


def _parse_body(body_json: str | None) -> Any:
    if body_json is None or body_json.strip() == "":
        return None
    return json.loads(body_json)


def register_tools(mcp: FastMCP, client: FocalboardClient) -> None:
    # --- notify / teams misc ---
    @mcp.tool()
    async def focalboard_handle_notify_admin_upgrade(team_id: str) -> str:
        """Notifies admins for upgrade request. GET /teams/{teamID}/notifyadminupgrade."""
        return await client.v2("GET", f"/teams/{team_id}/notifyadminupgrade")

    # --- boards root ---
    @mcp.tool()
    async def focalboard_create_board(body_json: str) -> str:
        """Creates a new board. Body: Board JSON (swagger #/definitions/Board)."""
        return await client.v2("POST", "/boards", json_body=_parse_body(body_json))

    @mcp.tool()
    async def focalboard_delete_boards_and_blocks(body_json: str) -> str:
        """Deletes boards and blocks. Body: DeleteBoardsAndBlocks JSON."""
        return await client.v2("DELETE", "/boards-and-blocks", json_body=_parse_body(body_json))

    @mcp.tool()
    async def focalboard_patch_boards_and_blocks(body_json: str) -> str:
        """Patches boards and blocks. Body: PatchBoardsAndBlocks JSON."""
        return await client.v2("PATCH", "/boards-and-blocks", json_body=_parse_body(body_json))

    @mcp.tool()
    async def focalboard_insert_boards_and_blocks(body_json: str) -> str:
        """Creates boards and blocks. Body: BoardsAndBlocks JSON."""
        return await client.v2("POST", "/boards-and-blocks", json_body=_parse_body(body_json))

    @mcp.tool()
    async def focalboard_delete_board(board_id: str) -> str:
        """Removes a board."""
        return await client.v2("DELETE", f"/boards/{board_id}")

    @mcp.tool()
    async def focalboard_get_board(board_id: str) -> str:
        """Returns a board."""
        return await client.v2("GET", f"/boards/{board_id}")

    @mcp.tool()
    async def focalboard_patch_board(board_id: str, body_json: str) -> str:
        """Partially updates a board. Body: BoardPatch JSON."""
        return await client.v2("PATCH", f"/boards/{board_id}", json_body=_parse_body(body_json))

    @mcp.tool()
    async def focalboard_archive_export_board(board_id: str) -> str:
        """Exports an archive of all blocks for one board."""
        return await client.v2("GET", f"/boards/{board_id}/archive/export")

    # --- blocks ---
    @mcp.tool()
    async def focalboard_get_blocks(
        board_id: str,
        parent_id: str | None = None,
        block_type: str | None = None,
    ) -> str:
        """Returns blocks for a board. Optional parent_id and block_type (query name: type)."""
        return await client.v2("GET", f"/boards/{board_id}/blocks", params=_q(parent_id=parent_id, type=block_type))

    @mcp.tool()
    async def focalboard_update_blocks(
        board_id: str,
        body_json: str,
        disable_notify: bool | None = None,
    ) -> str:
        """Insert or update blocks (POST). Body: Block[]."""
        params = _q(disable_notify="true" if disable_notify else None)
        return await client.v2(
            "POST",
            f"/boards/{board_id}/blocks",
            json_body=_parse_body(body_json),
            params=params,
        )

    @mcp.tool()
    async def focalboard_patch_blocks(
        board_id: str,
        body_json: str,
        disable_notify: bool | None = None,
    ) -> str:
        """Batch patch blocks. Body: BlockPatchBatch JSON."""
        params = _q(disable_notify="true" if disable_notify else None)
        return await client.v2(
            "PATCH",
            f"/boards/{board_id}/blocks",
            json_body=_parse_body(body_json),
            params=params,
        )

    @mcp.tool()
    async def focalboard_delete_block(
        board_id: str,
        block_id: str,
        disable_notify: bool | None = None,
    ) -> str:
        """Deletes a block."""
        params = _q(disable_notify="true" if disable_notify else None)
        return await client.v2("DELETE", f"/boards/{board_id}/blocks/{block_id}", params=params)

    @mcp.tool()
    async def focalboard_patch_block(
        board_id: str,
        block_id: str,
        body_json: str,
        disable_notify: bool | None = None,
    ) -> str:
        """Patches one block. Body: BlockPatch JSON."""
        params = _q(disable_notify="true" if disable_notify else None)
        return await client.v2(
            "PATCH",
            f"/boards/{board_id}/blocks/{block_id}",
            json_body=_parse_body(body_json),
            params=params,
        )

    @mcp.tool()
    async def focalboard_duplicate_block(board_id: str, block_id: str) -> str:
        """Duplicates a block; returns new blocks."""
        return await client.v2("POST", f"/boards/{board_id}/blocks/{block_id}/duplicate")

    @mcp.tool()
    async def focalboard_undelete_block(board_id: str, block_id: str) -> str:
        """Undeletes a block."""
        return await client.v2("POST", f"/boards/{board_id}/blocks/{block_id}/undelete")

    # --- cards ---
    @mcp.tool()
    async def focalboard_get_cards(
        board_id: str,
        page: int | None = None,
        per_page: int | None = None,
    ) -> str:
        """Lists cards for a board (paginated). Each card's Status is under properties[{statusPropertyId}] = optionId (not a string like \"not started\"); use focalboard_get_board to see cardProperties and focalboard_list_cards_by_status to filter by label."""
        return await client.v2("GET", f"/boards/{board_id}/cards", params=_q(page=page, per_page=per_page))

    @mcp.tool()
    async def focalboard_list_cards_by_status(board_id: str, status: str) -> str:
        """Returns all cards whose Status select matches status (e.g. \"Not Started\", \"In Progress\") for this board. Resolves option IDs from the board schema — use this when asked for cards by status. Web URLs look like /{boardId}/{viewId}/{cardId}; the first segment is board_id (not the view id)."""
        return await list_cards_by_status_label(client, board_id, status)

    @mcp.tool()
    async def focalboard_create_card(
        board_id: str,
        body_json: str,
        disable_notify: bool | None = None,
    ) -> str:
        """Creates a card. Body: Card JSON."""
        params = _q(disable_notify="true" if disable_notify else None)
        return await client.v2(
            "POST",
            f"/boards/{board_id}/cards",
            json_body=_parse_body(body_json),
            params=params,
        )

    @mcp.tool()
    async def focalboard_duplicate_board(board_id: str) -> str:
        """Duplicates a board and its blocks."""
        return await client.v2("POST", f"/boards/{board_id}/duplicate")

    @mcp.tool()
    async def focalboard_join_board(board_id: str) -> str:
        """Become a member of a board."""
        return await client.v2("POST", f"/boards/{board_id}/join")

    @mcp.tool()
    async def focalboard_leave_board(board_id: str) -> str:
        """Remove your membership from a board."""
        return await client.v2("POST", f"/boards/{board_id}/leave")

    @mcp.tool()
    async def focalboard_get_members_for_board(board_id: str) -> str:
        """Returns board members."""
        return await client.v2("GET", f"/boards/{board_id}/members")

    @mcp.tool()
    async def focalboard_add_member(board_id: str, body_json: str) -> str:
        """Adds a board member. Body: BoardMember JSON."""
        return await client.v2("POST", f"/boards/{board_id}/members", json_body=_parse_body(body_json))

    @mcp.tool()
    async def focalboard_delete_member(board_id: str, user_id: str) -> str:
        """Removes a member from a board."""
        return await client.v2("DELETE", f"/boards/{board_id}/members/{user_id}")

    @mcp.tool()
    async def focalboard_update_member(board_id: str, user_id: str, body_json: str) -> str:
        """Updates a board member. Body: BoardMember JSON."""
        return await client.v2("PUT", f"/boards/{board_id}/members/{user_id}", json_body=_parse_body(body_json))

    @mcp.tool()
    async def focalboard_get_board_metadata(board_id: str) -> str:
        """Returns board metadata (license features)."""
        return await client.v2("GET", f"/boards/{board_id}/metadata")

    @mcp.tool()
    async def focalboard_get_sharing(board_id: str) -> str:
        """Returns sharing settings for a board."""
        return await client.v2("GET", f"/boards/{board_id}/sharing")

    @mcp.tool()
    async def focalboard_post_sharing(board_id: str, body_json: str) -> str:
        """Sets sharing for a board. Body: Sharing JSON."""
        return await client.v2("POST", f"/boards/{board_id}/sharing", json_body=_parse_body(body_json))

    @mcp.tool()
    async def focalboard_undelete_board(board_id: str) -> str:
        """Undeletes a board."""
        return await client.v2("POST", f"/boards/{board_id}/undelete")

    @mcp.tool()
    async def focalboard_search_all_boards(q: str) -> str:
        """Search boards (global)."""
        return await client.v2("GET", "/boards/search", params={"q": q})

    # --- card by id (PATCH path matches server: /cards/{id}, not swagger /cards/{id}/cards) ---
    @mcp.tool()
    async def focalboard_get_card(card_id: str) -> str:
        """Fetches a card by id."""
        return await client.v2("GET", f"/cards/{card_id}")

    @mcp.tool()
    async def focalboard_patch_card(
        card_id: str,
        body_json: str,
        disable_notify: bool | None = None,
    ) -> str:
        """Patches a card. Body: CardPatch JSON. Uses PATCH /cards/{cardID} (server route)."""
        params = _q(disable_notify="true" if disable_notify else None)
        return await client.v2(
            "PATCH",
            f"/cards/{card_id}",
            json_body=_parse_body(body_json),
            params=params,
        )

    @mcp.tool()
    async def focalboard_get_client_config() -> str:
        """Returns client configuration (public)."""
        return await client.v2("GET", "/clientConfig")

    @mcp.tool()
    async def focalboard_get_file(team_id: str, board_id: str, filename: str) -> str:
        """Downloads a file from the board file store (binary returned as JSON with base64)."""
        return await client.v2("GET", f"/files/teams/{team_id}/{board_id}/{filename}")

    @mcp.tool()
    async def focalboard_hello() -> str:
        """Health: GET /hello (no /api/v2)."""
        return await client.system("GET", "/hello")

    @mcp.tool()
    async def focalboard_cloud_limits() -> str:
        """Cloud limits (cloud deployments)."""
        return await client.v2("GET", "/limits")

    @mcp.tool()
    async def focalboard_login(body_json: str) -> str:
        """Login. Body: LoginRequest JSON (username, password, type, email, mfaToken). Returns token."""
        return await client.v2("POST", "/login", json_body=_parse_body(body_json))

    @mcp.tool()
    async def focalboard_logout() -> str:
        """Logout current session."""
        return await client.v2("POST", "/logout")

    @mcp.tool()
    async def focalboard_ping() -> str:
        """Server metadata JSON. GET /ping (no /api/v2)."""
        return await client.system("GET", "/ping")

    @mcp.tool()
    async def focalboard_register(body_json: str) -> str:
        """Register new user. Body: RegisterRequest JSON."""
        return await client.v2("POST", "/register", json_body=_parse_body(body_json))

    @mcp.tool()
    async def focalboard_handle_statistics() -> str:
        """Server statistics (plugin / analytics)."""
        return await client.v2("GET", "/statistics")

    @mcp.tool()
    async def focalboard_create_subscription(body_json: str) -> str:
        """Create a block subscription. Body: Subscription JSON."""
        return await client.v2("POST", "/subscriptions", json_body=_parse_body(body_json))

    @mcp.tool()
    async def focalboard_delete_subscription(block_id: str, subscriber_id: str) -> str:
        """Delete a subscription."""
        return await client.v2("DELETE", f"/subscriptions/{block_id}/{subscriber_id}")

    @mcp.tool()
    async def focalboard_get_subscriptions(subscriber_id: str) -> str:
        """List subscriptions for a subscriber."""
        return await client.v2("GET", f"/subscriptions/{subscriber_id}")

    @mcp.tool()
    async def focalboard_onboard(team_id: str) -> str:
        """Onboards a user on Boards."""
        return await client.v2("POST", f"/teams/{team_id}/onboard")

    @mcp.tool()
    async def focalboard_get_teams() -> str:
        """List teams for the current user."""
        return await client.v2("GET", "/teams")

    @mcp.tool()
    async def focalboard_get_team(team_id: str) -> str:
        """Get one team."""
        return await client.v2("GET", f"/teams/{team_id}")

    @mcp.tool()
    async def focalboard_archive_export_team(team_id: str) -> str:
        """Export team archive."""
        return await client.v2("GET", f"/teams/{team_id}/archive/export")

    @mcp.tool()
    async def focalboard_archive_import(team_id: str, archive_file_path: str) -> str:
        """Import archive. archive_file_path: local path to .boardarchive file (multipart)."""
        return await client.v2_multipart_archive(team_id, archive_file_path)

    @mcp.tool()
    async def focalboard_get_boards(team_id: str) -> str:
        """List boards in a team."""
        return await client.v2("GET", f"/teams/{team_id}/boards")

    @mcp.tool()
    async def focalboard_upload_file(team_id: str, board_id: str, file_path: str) -> str:
        """Upload a file to a board. file_path: local path. Uses POST /teams/{teamID}/{boardID}/files, field 'file'."""
        return await client.v2_upload_file(team_id, board_id, file_path)

    @mcp.tool()
    async def focalboard_handle_team_boards_insights(
        team_id: str,
        time_range: str,
        page: str,
        per_page: str,
    ) -> str:
        """Team boards insights (octoClient: /teams/{teamId}/boards/insights)."""
        return await client.v2(
            "GET",
            f"/teams/{team_id}/boards/insights",
            params={"time_range": time_range, "page": page, "per_page": per_page},
        )

    @mcp.tool()
    async def focalboard_search_boards(team_id: str, q: str, field: str | None = None) -> str:
        """Search boards within a team. Optional field: title or property_name."""
        return await client.v2("GET", f"/teams/{team_id}/boards/search", params=_q(q=q, field=field))

    @mcp.tool()
    async def focalboard_search_linkable_boards(team_id: str, q: str) -> str:
        """Search linkable boards in a team."""
        return await client.v2("GET", f"/teams/{team_id}/boards/search/linkable", params={"q": q})

    @mcp.tool()
    async def focalboard_get_user_category_boards(team_id: str) -> str:
        """User board categories."""
        return await client.v2("GET", f"/teams/{team_id}/categories")

    @mcp.tool()
    async def focalboard_create_category(team_id: str, body_json: str) -> str:
        """Create a category. Body: Category JSON."""
        return await client.v2("POST", f"/teams/{team_id}/categories", json_body=_parse_body(body_json))

    @mcp.tool()
    async def focalboard_delete_category(team_id: str, category_id: str) -> str:
        """Delete a category."""
        return await client.v2("DELETE", f"/teams/{team_id}/categories/{category_id}")

    @mcp.tool()
    async def focalboard_update_category(team_id: str, category_id: str, body_json: str) -> str:
        """Update a category. Body: Category JSON."""
        return await client.v2(
            "PUT",
            f"/teams/{team_id}/categories/{category_id}",
            json_body=_parse_body(body_json),
        )

    @mcp.tool()
    async def focalboard_update_category_board(team_id: str, category_id: str, board_id: str) -> str:
        """Assign a board to a category."""
        return await client.v2(
            "POST",
            f"/teams/{team_id}/categories/{category_id}/boards/{board_id}",
        )

    @mcp.tool()
    async def focalboard_search_my_channels(team_id: str, search: str | None = None) -> str:
        """Search Mattermost channels (plugin)."""
        return await client.v2("GET", f"/teams/{team_id}/channels", params=_q(search=search))

    @mcp.tool()
    async def focalboard_get_channel(team_id: str, channel_id: str) -> str:
        """Get a Mattermost channel (plugin)."""
        return await client.v2("GET", f"/teams/{team_id}/channels/{channel_id}")

    @mcp.tool()
    async def focalboard_regenerate_signup_token(team_id: str) -> str:
        """Regenerate team signup token (personal server)."""
        return await client.v2("POST", f"/teams/{team_id}/regenerate_signup_token")

    @mcp.tool()
    async def focalboard_get_templates(team_id: str) -> str:
        """List template boards for a team."""
        return await client.v2("GET", f"/teams/{team_id}/templates")

    @mcp.tool()
    async def focalboard_get_team_users(
        team_id: str,
        search: str | None = None,
        exclude_bots: bool | None = None,
    ) -> str:
        """List/search users in a team."""
        params = _q(search=search, exclude_bots="true" if exclude_bots else None)
        return await client.v2("GET", f"/teams/{team_id}/users", params=params)

    @mcp.tool()
    async def focalboard_get_users_list(body_json: str) -> str:
        """Batch-get users by ids. Body: JSON string array of user IDs, e.g. [\"id1\",\"id2\"]."""
        return await client.v2("POST", "/users", json_body=_parse_body(body_json))

    @mcp.tool()
    async def focalboard_get_user(user_id: str) -> str:
        """Get one user."""
        return await client.v2("GET", f"/users/{user_id}")

    @mcp.tool()
    async def focalboard_change_password(user_id: str, body_json: str) -> str:
        """Change password. Body: ChangePasswordRequest JSON."""
        return await client.v2("POST", f"/users/{user_id}/changepassword", json_body=_parse_body(body_json))

    @mcp.tool()
    async def focalboard_update_user_config(user_id: str, body_json: str) -> str:
        """Update user config. Body: UserPreferencesPatch JSON. Server uses PUT."""
        return await client.v2("PUT", f"/users/{user_id}/config", json_body=_parse_body(body_json))

    @mcp.tool()
    async def focalboard_get_me(team_id: str | None = None, channel_id: str | None = None) -> str:
        """Current user. Optional team_id and channel_id (sent as teamID and channelID query params)."""
        return await client.v2("GET", "/users/me", params=_q(teamID=team_id, channelID=channel_id))

    @mcp.tool()
    async def focalboard_get_user_boards_insights(
        team_id: str,
        time_range: str,
        page: str,
        per_page: str,
    ) -> str:
        """User boards insights (octoClient: /users/me/boards/insights?team_id=...)."""
        return await client.v2(
            "GET",
            "/users/me/boards/insights",
            params={
                "team_id": team_id,
                "time_range": time_range,
                "page": page,
                "per_page": per_page,
            },
        )

    @mcp.tool()
    async def focalboard_get_user_config() -> str:
        """User preferences array."""
        return await client.v2("GET", "/users/me/config")

    @mcp.tool()
    async def focalboard_get_my_memberships() -> str:
        """Current user's board memberships."""
        return await client.v2("GET", "/users/me/memberships")
