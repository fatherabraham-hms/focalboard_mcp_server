from __future__ import annotations

import json
from typing import Any

import httpx

from focalboard_mcp_server.config import Settings
from focalboard_mcp_server.responses import format_http_response

CSRF_HEADER = ("X-Requested-With", "XMLHttpRequest")


class FocalboardClient:
    """Async HTTP client for Focalboard: /api/v2 (CSRF + auth) and system routes (/hello, /ping)."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._base = settings.base_url.rstrip("/")
        timeout = httpx.Timeout(settings.timeout_seconds)
        self._client = httpx.AsyncClient(timeout=timeout)

    async def aclose(self) -> None:
        await self._client.aclose()

    def _auth_headers(self, *, json_body: bool) -> dict[str, str]:
        h: dict[str, str] = {CSRF_HEADER[0]: CSRF_HEADER[1]}
        if self._settings.token:
            h["Authorization"] = f"Bearer {self._settings.token}"
        if self._settings.mattermost_user_id:
            h["Mattermost-User-Id"] = self._settings.mattermost_user_id
        if json_body:
            h["Content-Type"] = "application/json"
        return h

    def _url_v2(self, path: str) -> str:
        p = path if path.startswith("/") else f"/{path}"
        return f"{self._base}/api/v2{p}"

    def _url_system(self, path: str) -> str:
        p = path if path.startswith("/") else f"/{path}"
        return f"{self._base}{p}"

    async def v2(
        self,
        method: str,
        path: str,
        *,
        json_body: Any | None = None,
        content: bytes | None = None,
        data: dict[str, Any] | None = None,
        files: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
    ) -> str:
        """Request under /api/v2 with CSRF and JSON body when provided."""
        url = self._url_v2(path)
        use_json = json_body is not None and content is None and files is None
        headers = self._auth_headers(json_body=use_json)
        if json_body is not None and use_json:
            resp = await self._client.request(method, url, headers=headers, params=params, json=json_body)
        elif content is not None:
            resp = await self._client.request(method, url, headers=headers, params=params, content=content)
        elif files is not None:
            h = {k: v for k, v in headers.items() if k.lower() != "content-type"}
            resp = await self._client.request(method, url, headers=h, params=params, files=files, data=data or {})
        elif data is not None:
            h = {k: v for k, v in headers.items() if k.lower() != "content-type"}
            resp = await self._client.request(method, url, headers=h, params=params, data=data)
        else:
            resp = await self._client.request(method, url, headers=headers, params=params)
        return format_http_response(resp)

    async def system(self, method: str, path: str, *, params: dict[str, Any] | None = None) -> str:
        """GET/POST for /hello and /ping (no /api/v2, no CSRF in server — send minimal headers)."""
        url = self._url_system(path)
        resp = await self._client.request(method, url, params=params)
        return format_http_response(resp)

    async def v2_multipart_archive(
        self,
        team_id: str,
        file_path: str,
    ) -> str:
        """POST archive import: multipart file field 'file'."""
        path = f"/teams/{team_id}/archive/import"
        url = self._url_v2(path)
        headers = self._auth_headers(json_body=False)
        del headers["Content-Type"]
        with open(file_path, "rb") as f:
            files = {"file": ("archive.boardarchive", f, "application/octet-stream")}
            resp = await self._client.post(url, headers=headers, files=files)
        return format_http_response(resp)

    async def v2_upload_file(
        self,
        team_id: str,
        board_id: str,
        file_path: str,
    ) -> str:
        """POST /teams/{teamID}/{boardID}/files — form field name is 'file' (UploadFormFileKey)."""
        path = f"/teams/{team_id}/{board_id}/files"
        url = self._url_v2(path)
        headers = self._auth_headers(json_body=False)
        del headers["Content-Type"]
        with open(file_path, "rb") as f:
            files = {"file": (file_path.split("/")[-1], f)}
            resp = await self._client.post(url, headers=headers, files=files)
        return format_http_response(resp)
