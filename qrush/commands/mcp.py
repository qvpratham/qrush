"""MCP commands: list / serve.

``serve`` deep-merges an MCP server entry into the chosen harness's JSON
config (``.mcp.json``, ``.vscode/mcp.json``, ``~/.claude.json``, or
``~/.qvantel/copilot/mcp.json``) without disturbing entries that are
already there. The merge logic is a pure function — see
:func:`merge_mcp_config` — so it's exercised independently of any file
IO.

``${workspace}`` placeholders inside ``args`` are substituted at install
time. The container reads ``QRUSH_HOST_PWD`` (passed by the wrapper
shell function as ``-e QRUSH_HOST_PWD="$(pwd)"``) so the placeholder
expands to the developer's actual host path, not ``/workspace``. Local
development falls back to the current working directory.
"""

from __future__ import annotations

import contextlib
import json
import os
from pathlib import Path
from typing import Any

import typer
from rich.table import Table

from qrush.core.harness import (
    Harness,
    Scope,
    mcp_config_root_key,
    resolve_path,
)
from qrush.core.registry import McpServer, load_registry
from qrush.core.selector import SelectorError, from_flags, pick
from qrush.ui.repl import CommandResult, register, shared_console
from qrush.ui.theme import S_ACCENT, S_DIM, S_FAINT

app = typer.Typer(name="mcp", help="List and install MCP servers.", no_args_is_help=True)


# ─── shared core ─────────────────────────────────────────────────────


def list_servers() -> None:
    """Render the registry as a three-column table."""
    registry = load_registry()
    console = shared_console()
    if not registry.servers:
        console.print("[faint]registry has no MCP servers[/]")
        return

    table = Table.grid(padding=(0, 2, 0, 0))
    table.add_column(style=S_ACCENT, no_wrap=True)
    table.add_column(style=S_DIM)
    table.add_column(style=S_FAINT)
    for server in registry.servers:
        table.add_row(server.name, server.description, _format_command(server))
    console.print(table)


def _format_command(server: McpServer) -> str:
    if not server.args:
        return server.command
    return f"{server.command} {' '.join(server.args)}"


def serve(
    name: str,
    *,
    scope: Scope | None = None,
    harness: Harness | None = None,
) -> Path:
    """Install an MCP server entry into the chosen harness's config file.

    Reads any pre-existing config, deep-merges this server entry into
    the right top-level key (``mcpServers`` for Claude, ``servers`` for
    Copilot), and writes the result back with two-space indent.
    """
    console = shared_console()
    registry = load_registry()
    server = registry.find(name)
    if server is None:
        console.print(f"[red]no MCP server named[/] [accent]{name}[/]")
        raise typer.Exit(1)

    final_scope, final_harness = pick(scope=scope, harness=harness)
    target = resolve_path("mcp", server.name, final_scope, final_harness)

    target.parent.mkdir(parents=True, exist_ok=True)
    existing = _read_json(target)
    server_spec = _spec_for_install(server)
    merged = merge_mcp_config(existing, server.name, server_spec, final_harness)
    target.write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")

    console.print(f"[green]✓[/] merged [accent]{server.name}[/] into [accent]{target}[/]")
    if final_scope == "global" and final_harness == "copilot":
        console.print(
            "[faint]ⓘ[/] VS Code reads global MCP from user settings.json — see"
            " sprint doc §9 footnote for the wiring snippet."
        )
    return target


def _spec_for_install(server: McpServer) -> dict[str, Any]:
    """Render one server's args + command with ``${workspace}`` substituted."""
    workspace = os.environ.get("QRUSH_HOST_PWD") or str(Path.cwd())
    spec: dict[str, Any] = {
        "command": server.command,
        "args": [arg.replace("${workspace}", workspace) for arg in server.args],
    }
    return spec


def _read_json(path: Path) -> dict[str, Any]:
    """Read a JSON file or return an empty dict (missing or empty file)."""
    if not path.exists():
        return {}
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return {}
    return json.loads(raw)


def merge_mcp_config(
    existing: dict[str, Any],
    server_name: str,
    server_spec: dict[str, Any],
    harness: Harness,
) -> dict[str, Any]:
    """Pure merge: drop ``server_spec`` under the harness-appropriate key.

    Other entries under that key are preserved untouched. Other top-level
    keys (e.g. user-set ``defaultModel`` blobs in ``~/.claude.json``) are
    also preserved.
    """
    result = dict(existing)
    root_key = mcp_config_root_key(harness)
    bucket_raw = result.get(root_key)
    bucket: dict[str, Any] = dict(bucket_raw) if isinstance(bucket_raw, dict) else {}
    bucket[server_name] = server_spec
    result[root_key] = bucket
    return result


# ─── Typer subcommands ──────────────────────────────────────────────


@app.command("list")
def cli_list() -> None:
    """List MCP servers from the registry."""
    list_servers()


@app.command("serve")
def cli_serve(
    name: str = typer.Argument(..., help="MCP server name to install."),
    scope: str | None = typer.Option(
        None, "--scope", help="project | global. Skips the picker if set."
    ),
    harness: str | None = typer.Option(
        None, "--harness", help="claude | copilot. Skips the picker if set."
    ),
) -> None:
    """Install an MCP server into the chosen harness's config."""
    try:
        scope_v, harness_v = from_flags(scope, harness)
    except SelectorError as exc:
        shared_console().print(f"[red]{exc}[/]")
        raise typer.Exit(2) from exc
    serve(name, scope=scope_v, harness=harness_v)


# ─── slash dispatch ─────────────────────────────────────────────────


def slash_handler(args: list[str]) -> CommandResult:
    console = shared_console()
    if not args:
        console.print("[faint]usage:[/] /mcp list | serve <name>")
        return CommandResult()

    subcmd, *rest = args
    if subcmd == "list":
        list_servers()
        return CommandResult()
    if subcmd == "serve":
        if not rest:
            console.print("[faint]usage:[/] /mcp serve <name>")
            return CommandResult()
        with contextlib.suppress(typer.Exit):
            serve(rest[0])
        return CommandResult()

    console.print(f"[red]unknown /mcp subcommand:[/] {subcmd}")
    return CommandResult()


register("mcp", slash_handler)
