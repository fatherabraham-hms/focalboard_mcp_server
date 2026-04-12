"""Status label filtering (property UUID + option id)."""

from __future__ import annotations

import json

import httpx
import pytest
import respx

from focalboard_mcp_server.card_status import (
    filter_cards_by_status_option,
    find_status_card_property,
    list_cards_by_status_label,
    option_id_for_label,
)
from focalboard_mcp_server.client import FocalboardClient
from focalboard_mcp_server.config import Settings


BOARD_MIN = {
    "id": "b1",
    "cardProperties": [
        {
            "id": "prop-status-uuid",
            "name": "Status",
            "type": "select",
            "options": [
                {"id": "opt-not-started", "value": "Not Started"},
                {"id": "opt-done", "value": "Completed 👋"},
            ],
        }
    ],
}


def test_find_status_property() -> None:
    p = find_status_card_property(BOARD_MIN)
    assert p is not None
    assert p["id"] == "prop-status-uuid"


def test_option_id_for_label_case_insensitive() -> None:
    p = find_status_card_property(BOARD_MIN)
    assert p is not None
    assert option_id_for_label(p, "not started") == "opt-not-started"
    assert option_id_for_label(p, "COMPLETED 👋") == "opt-done"


def test_filter_cards() -> None:
    cards = [
        {"id": "c1", "properties": {"prop-status-uuid": "opt-not-started"}},
        {"id": "c2", "properties": {"prop-status-uuid": "opt-done"}},
    ]
    f = filter_cards_by_status_option(cards, "prop-status-uuid", "opt-not-started")
    assert [c["id"] for c in f] == ["c1"]


@pytest.mark.asyncio
async def test_list_cards_by_status_end_to_end_mocked() -> None:
    settings = Settings(base_url="http://example.com", token="t")
    client = FocalboardClient(settings)
    board_id = "b1"

    with respx.mock:
        respx.get(f"http://example.com/api/v2/boards/{board_id}").mock(
            return_value=httpx.Response(200, json=BOARD_MIN)
        )
        respx.get(f"http://example.com/api/v2/boards/{board_id}/cards").mock(
            return_value=httpx.Response(
                200,
                json=[
                    {
                        "id": "c1",
                        "properties": {"prop-status-uuid": "opt-not-started"},
                    },
                    {
                        "id": "c2",
                        "properties": {"prop-status-uuid": "opt-done"},
                    },
                ],
            )
        )

        out = await list_cards_by_status_label(client, board_id, "Not Started")
        await client.aclose()

    data = json.loads(out)
    assert data["matchCount"] == 1
    assert data["cards"][0]["id"] == "c1"


@pytest.mark.asyncio
async def test_live_board_has_two_not_started_if_env() -> None:
    """Optional: run against real Focalboard when FOCALBOARD_LIVE_TEST=1 (same machine as user)."""
    import os

    if os.environ.get("FOCALBOARD_LIVE_TEST") != "1":
        pytest.skip("set FOCALBOARD_LIVE_TEST=1 to run live API check")

    settings = Settings(
        base_url="http://127.0.0.1:8000",
        token=os.environ.get("FOCALBOARD_LIVE_TOKEN", ""),
    )
    if not settings.token:
        pytest.skip("FOCALBOARD_LIVE_TOKEN required")

    client = FocalboardClient(settings)
    board_id = "b3nxyt7bseifpig9f4mxwiyh4fr"
    want = {"c6uezdpamz7g68n63ct588cifuh", "crakdejykwfnc9yhe81pisn4fih"}

    try:
        out = await list_cards_by_status_label(client, board_id, "Not Started")
    finally:
        await client.aclose()

    data = json.loads(out)
    assert "error" not in data or data.get("matchCount") is not None
    ids = {c["id"] for c in data.get("cards", [])}
    assert want <= ids, f"expected both demo cards in Not Started: {ids & want}"
