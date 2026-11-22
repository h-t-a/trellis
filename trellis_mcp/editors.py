"""Multi-IDE MCP configuration bridge for editors beyond Claude Code and Antigravity.

Generates editor-specific `mcpServers`/`servers` JSON from one source of truth so
VS Code, JetBrains, Cursor, Windsurf, and Claude Code all point at the same
zero-dependency `python -m trellis_mcp` server ([REQ-P3-01]).
"""

from __future__ import annotations

import json
import shutil
import time
from pathlib import Path
from typing import Any

SERVER_NAME = "trellis-mcp"

SUPPORTED_EDITORS: tuple[str, ...] = (
    "vscode",
    "jetbrains",
    "cursor",
    "windsurf",
    "claude",
)

# Workspace-relative destination for editors that support a project config file.
CONFIG_PATHS: dict[str, str] = {
    "vscode": ".vscode/mcp.json",
    "cursor": ".cursor/mcp.json",
    "windsurf": ".windsurf/mcp.json",
    "claude": ".mcp.json",
}


def _server_entry(remote_url: str | None, env_var: str, python_cmd: str) -> dict[str, Any]:
    if remote_url:
        return {
            "url": remote_url.rstrip("/") + "/mcp",
            "headers": {"Authorization": f"Bearer ${{env:{env_var}}}"},
        }
    return {
        "command": python_cmd,
        "args": ["-m", "trellis_mcp"],
        "env": {"PYTHONPATH": "."},
    }


def render_editor_config(
    editor: str,
    remote_url: str | None = None,
    env_var: str = "TRELLIS_API_KEY",
    python_cmd: str = "python",
    server_name: str = SERVER_NAME,
) -> dict[str, Any]:
    """Return the MCP configuration payload for a supported editor."""
    key = editor.strip().lower()
    if key not in SUPPORTED_EDITORS:
        raise ValueError(
            f"Unsupported editor '{editor}'. Choose one of: {', '.join(SUPPORTED_EDITORS)}"
        )

    entry = _server_entry(remote_url, env_var, python_cmd)
    if key == "vscode":
        transport = "http" if remote_url else "stdio"
        return {"servers": {server_name: {"type": transport, **entry}}}

    return {"mcpServers": {server_name: entry}}


def editor_config_path(editor: str, workspace_root: Path) -> Path | None:
    """Return the conventional workspace config path, or None for in-IDE-only editors."""
    rel = CONFIG_PATHS.get(editor.strip().lower())
    return (workspace_root / rel) if rel else None


def write_editor_config(
    editor: str,
    workspace_root: Path,
    remote_url: str | None = None,
    env_var: str = "TRELLIS_API_KEY",
    output_path: Path | None = None,
) -> Path:
    """Safely merge the generated config into an existing or new editor MCP JSON file ([REQ-P3-01, REQ-TRL-53])."""
    config = render_editor_config(
        editor, remote_url=remote_url, env_var=env_var
    )
    target = output_path or editor_config_path(editor, workspace_root)
    if target is None:
        raise ValueError(
            f"Editor '{editor}' has no standard workspace file; pass an explicit --config-out path."
        )

    section_key = "servers" if "servers" in config else "mcpServers"
    data: dict[str, Any] = {section_key: {}}
    if target.exists():
        raw_existing = target.read_text(encoding="utf-8")
        try:
            loaded = json.loads(raw_existing)
        except json.JSONDecodeError as exc:
            backup = target.with_name(f"{target.name}.bak.{int(time.time())}")
            shutil.copy2(target, backup)
            raise ValueError(
                f"Refusing to overwrite malformed editor MCP config `{target}` (backup saved to `{backup.name}`): {exc}"
            ) from exc
        if not isinstance(loaded, dict):
            backup = target.with_name(f"{target.name}.bak.{int(time.time())}")
            shutil.copy2(target, backup)
            raise ValueError(
                f"Refusing to overwrite non-object editor MCP config `{target}` (backup saved to `{backup.name}`)."
            )
        data = loaded

    if section_key not in data or not isinstance(data[section_key], dict):
        data[section_key] = {}
    for srv_name, srv_cfg in config[section_key].items():
        data[section_key][srv_name] = srv_cfg

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return target
