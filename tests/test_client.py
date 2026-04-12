"""HTTP client behavior (CSRF, routes)."""

from __future__ import annotations

import httpx
import pytest
import respx

from focalboard_mcp_server.client import FocalboardClient
from focalboard_mcp_server.config import Settings


@pytest.fixture
def settings() -> Settings:
    return Settings(base_url="http://example.com", token="test-token")


@pytest.mark.asyncio
async def test_v2_sends_csrf_and_bearer(settings: Settings) -> None:
    with respx.mock:
        route = respx.get("http://example.com/api/v2/boards/b1").mock(
            return_value=httpx.Response(200, json={"id": "b1"})
        )
        client = FocalboardClient(settings)
        await client.v2("GET", "/boards/b1")
        await client.aclose()

    assert route.called
    sent = route.calls[0].request
    assert sent.headers.get("X-Requested-With") == "XMLHttpRequest"
    assert sent.headers.get("Authorization") == "Bearer test-token"


@pytest.mark.asyncio
async def test_patch_card_uses_cards_path_not_swagger_typo(settings: Settings) -> None:
    with respx.mock:
        route = respx.patch("http://example.com/api/v2/cards/c1").mock(
            return_value=httpx.Response(200, json={"id": "c1"})
        )
        client = FocalboardClient(settings)
        await client.v2("PATCH", "/cards/c1", json_body={"title": "x"})
        await client.aclose()

    assert route.called
    assert route.calls[0].request.url.path == "/api/v2/cards/c1"


@pytest.mark.asyncio
async def test_system_routes_no_api_prefix(settings: Settings) -> None:
    with respx.mock:
        route = respx.get("http://example.com/hello").mock(return_value=httpx.Response(200, text="Hello"))
        client = FocalboardClient(settings)
        await client.system("GET", "/hello")
        await client.aclose()

    assert route.called
