from __future__ import annotations

import base64
import json
from typing import Any

import httpx


def _truncate(s: str, max_len: int = 500_000) -> str:
    if len(s) <= max_len:
        return s
    return s[:max_len] + f"\n... [truncated, total length {len(s)}]"


def format_http_response(response: httpx.Response, *, max_text: int = 500_000) -> str:
    """Turn an httpx response into a string for MCP tool results."""
    ct = (response.headers.get("content-type") or "").split(";")[0].strip().lower()

    if response.status_code < 200 or response.status_code >= 300:
        body = response.text
        try:
            err = response.json()
            body = json.dumps(err, indent=2)
        except Exception:
            pass
        return (
            f"HTTP {response.status_code} {response.reason_phrase}\n"
            f"Content-Type: {response.headers.get('content-type', '')}\n\n"
            f"{_truncate(body, max_text)}"
        )

    if "application/json" in ct or ct.endswith("+json"):
        try:
            data: Any = response.json()
            return json.dumps(data, indent=2, ensure_ascii=False)
        except Exception:
            pass

    if ct.startswith("text/") or ct in ("", "application/javascript"):
        return _truncate(response.text, max_text)

    raw = response.content
    b64 = base64.standard_b64encode(raw).decode("ascii")
    return json.dumps(
        {
            "content_type": response.headers.get("content-type"),
            "byte_length": len(raw),
            "base64": b64,
        },
        indent=2,
    )
