"""Resolve Kanban Status (select property) and filter cards — Focalboard uses property UUIDs and option IDs, not plain strings."""

from __future__ import annotations

import json
from typing import Any

from focalboard_mcp_server.client import FocalboardClient


def _json_from_tool_body(raw: str) -> tuple[Any | None, str | None]:
    """Parse client.v2 JSON body; return (data, None) or (None, error_message)."""
    if raw.lstrip().startswith("HTTP "):
        return None, raw
    try:
        return json.loads(raw), None
    except json.JSONDecodeError as e:
        return None, f"Invalid JSON from API: {e}\n{raw[:2000]}"


def find_status_card_property(board: dict[str, Any]) -> dict[str, Any] | None:
    """Return the cardProperty for the standard \"Status\" select, if present."""
    for prop in board.get("cardProperties") or []:
        if not isinstance(prop, dict):
            continue
        if prop.get("type") != "select":
            continue
        if prop.get("name", "").strip().lower() == "status":
            return prop
    return None


def option_id_for_label(status_prop: dict[str, Any], label: str) -> str | None:
    """Match option value case-insensitively (e.g. \"Not Started\")."""
    want = label.strip().lower()
    for opt in status_prop.get("options") or []:
        if not isinstance(opt, dict):
            continue
        val = str(opt.get("value", "")).strip().lower()
        if val == want:
            return str(opt.get("id")) if opt.get("id") is not None else None
    return None


def filter_cards_by_status_option(
    cards: list[dict[str, Any]],
    property_id: str,
    option_id: str,
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for c in cards:
        props = c.get("properties") or {}
        if props.get(property_id) == option_id:
            out.append(c)
    return out


async def _fetch_all_cards_v2(client: FocalboardClient, board_id: str) -> tuple[list[dict[str, Any]] | None, str | None]:
    """Paginate GET /boards/{id}/cards until a short page."""
    merged: list[dict[str, Any]] = []
    page = 0
    per_page = 100
    while True:
        raw = await client.v2(
            "GET",
            f"/boards/{board_id}/cards",
            params={"page": page, "per_page": per_page},
        )
        data, err = _json_from_tool_body(raw)
        if err:
            return None, err
        if not isinstance(data, list):
            return None, f"Expected JSON array from /cards, got: {type(data).__name__}"
        merged.extend(data)
        if len(data) < per_page:
            break
        page += 1
        if page > 1000:
            return None, "Stopped after 1000 pages (sanity limit)"
    return merged, None


async def list_cards_by_status_label(client: FocalboardClient, board_id: str, status: str) -> str:
    """
    Load board schema, resolve Status option id for the given label, return matching cards as JSON.
    """
    board_raw = await client.v2("GET", f"/boards/{board_id}")
    board, err = _json_from_tool_body(board_raw)
    if err:
        return err
    if not isinstance(board, dict):
        return f"Expected board object from API, got: {type(board).__name__}"

    st_prop = find_status_card_property(board)
    if not st_prop:
        return json.dumps(
            {
                "error": 'No select property named "Status" on this board.',
                "hint": "Use focalboard_get_board to inspect cardProperties.",
            },
            indent=2,
        )

    prop_id = st_prop.get("id")
    if not prop_id:
        return json.dumps({"error": "Status property has no id"}, indent=2)

    opt_id = option_id_for_label(st_prop, status)
    if not opt_id:
        labels = [str(o.get("value")) for o in (st_prop.get("options") or []) if isinstance(o, dict)]
        return json.dumps(
            {
                "error": f"No Status option matches {status!r}",
                "available_status_values": labels,
            },
            indent=2,
            ensure_ascii=False,
        )

    cards, err = await _fetch_all_cards_v2(client, board_id)
    if err:
        return err
    assert cards is not None
    filtered = filter_cards_by_status_option(cards, str(prop_id), opt_id)

    return json.dumps(
        {
            "boardId": board_id,
            "statusPropertyId": prop_id,
            "statusOptionId": opt_id,
            "statusLabel": status.strip(),
            "matchCount": len(filtered),
            "cards": filtered,
        },
        indent=2,
        ensure_ascii=False,
    )
