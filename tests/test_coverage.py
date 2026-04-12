"""Ensure every swagger operationId maps to a registered MCP tool."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SWAGGER_URL = "https://raw.githubusercontent.com/mattermost-community/focalboard/main/server/swagger/swagger.yml"
TOOLS_PY = ROOT / "src" / "focalboard_mcp_server" / "tools.py"
# Helpers not generated from swagger (convenience wrappers).
EXTRA_TOOLS = frozenset({"focalboard_list_cards_by_status"})


def operation_id_to_tool_name(op_id: str) -> str:
    s = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", op_id)
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s)
    return "focalboard_" + s.lower()


def test_every_operation_id_has_tool() -> None:
    import httpx

    r = httpx.get(SWAGGER_URL, timeout=30)
    r.raise_for_status()
    doc = yaml.safe_load(r.text)
    paths = doc.get("paths") or {}
    op_ids: list[str] = []
    for path_item in paths.values():
        if not isinstance(path_item, dict):
            continue
        for method_def in path_item.values():
            if not isinstance(method_def, dict):
                continue
            oid = method_def.get("operationId")
            if oid:
                op_ids.append(oid)

    assert len(op_ids) == 72, f"expected 72 operationIds from swagger, got {len(op_ids)}"

    text = TOOLS_PY.read_text(encoding="utf-8")
    defined = set(re.findall(r"async def (focalboard_\w+)\s*\(", text))

    expected = {operation_id_to_tool_name(o) for o in op_ids}
    missing = expected - defined
    extra = defined - expected - EXTRA_TOOLS

    assert not missing, f"Missing tools for operationIds: {sorted(missing)}"
    assert not extra, f"Extra tools not in swagger: {sorted(extra)}"


def test_tool_name_mapping_examples() -> None:
    assert operation_id_to_tool_name("handleNotifyAdminUpgrade") == "focalboard_handle_notify_admin_upgrade"
    assert operation_id_to_tool_name("createBoard") == "focalboard_create_board"
    assert operation_id_to_tool_name("getUsersList") == "focalboard_get_users_list"
