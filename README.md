# Focalboard MCP server

Model Context Protocol (stdio) server for the [Focalboard](https://github.com/mattermost-community/focalboard) REST API (`/api/v2`).

## Configuration

Copy `.env.example` to `.env` for local defaults, or export variables in your shell.

Environment variables (prefix `FOCALBOARD_`):

| Variable | Description |
|----------|-------------|
| `BASE_URL` | Server origin, e.g. `http://localhost:8000` (no `/api/v2` suffix). |
| `TOKEN` | Session token for `Authorization: Bearer` (after `login` or single-user mode). |
| `MATTERMOST_USER_ID` | Optional; for Mattermost plugin mode, sets `Mattermost-User-Id`. |

All `/api/v2` requests send `X-Requested-With: XMLHttpRequest` (required by the server).

## Install

From [PyPI](https://pypi.org/project/focalboard-mcp-server/) (after the first release is published):

```bash
pip install focalboard-mcp-server
```

From a clone:

```bash
pip install -e .
```

## Run

```bash
cd /path/to/focalboard_mcp_server
python -m venv .venv
.venv/bin/pip install -e .
export FOCALBOARD_BASE_URL=http://localhost:8000
export FOCALBOARD_TOKEN=your_session_token
.venv/bin/python -m focalboard_mcp_server
```

### Cursor MCP (stdio)

Add to your MCP config (e.g. Cursor **Settings → MCP**):

```json
{
  "mcpServers": {
    "focalboard": {
      "command": "/path/to/focalboard_mcp_server/.venv/bin/python",
      "args": ["-m", "focalboard_mcp_server"],
      "env": {
        "FOCALBOARD_BASE_URL": "http://localhost:8000",
        "FOCALBOARD_TOKEN": "your_session_token"
      }
    }
  }
}
```

## License

MIT — see [LICENSE](LICENSE).

## Publishing (maintainers)

1. On [PyPI](https://pypi.org/), register the project and add a **Trusted Publisher** for GitHub (`fatherabraham-hms/focalboard_mcp_server`, workflow `publish-pypi.yml`). See [PyPI trusted publishers](https://docs.pypi.org/trusted-publishers/).
2. Bump `version` in `pyproject.toml`, commit, push to `main`.
3. Create a **GitHub Release** (tag the commit, e.g. `v0.1.0`). The **Publish to PyPI** workflow uploads the sdist/wheel.

Until the first PyPI release exists, install with `pip install git+https://github.com/fatherabraham-hms/focalboard_mcp_server.git`.

## Development

The virtual environment lives in **`.venv`** (with a leading dot), not `venv`.

```bash
.venv/bin/pip install -e ".[dev]"
.venv/bin/pytest tests/ -v
```

## Notes

- `focalboard_patch_card` uses `PATCH /api/v2/cards/{cardID}` (the live route); published swagger lists a different path.
- `focalboard_update_user_config` uses **PUT** `/users/{userID}/config` to match the server.
- `focalboard_upload_file` posts multipart field **`file`** to `/teams/{teamID}/{boardID}/files`.
- `focalboard_hello` and `focalboard_ping` call `/hello` and `/ping` at the server root (not under `/api/v2`).
