"""Typer root + interactive launcher."""

from __future__ import annotations

import sys

import typer
from rich.console import Console

from qrush import __version__
from qrush.commands import agents as agents_cmd
from qrush.commands import mcp as mcp_cmd
from qrush.commands import setup as setup_cmd
from qrush.commands import skills as skills_cmd
from qrush.ui.repl import run_repl
from qrush.ui.splash import SplashState, gather_runtime_state, render_splash

app = typer.Typer(
    name="qrush",
    help="Qvantel runtime CLI — skills, agents, and MCP servers.",
    no_args_is_help=False,
    add_completion=False,
)

app.add_typer(skills_cmd.app, name="skills")
app.add_typer(agents_cmd.app, name="agents")
app.add_typer(mcp_cmd.app, name="mcp")
app.add_typer(setup_cmd.app, name="setup")


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"qrush {__version__}")
        raise typer.Exit()


@app.callback(invoke_without_command=True)
def root(
    ctx: typer.Context,
    version: bool = typer.Option(
        False,
        "--version",
        "-V",
        help="Show version and exit.",
        callback=_version_callback,
        is_eager=True,
    ),
) -> None:
    """Entry point: with no subcommand, render the splash and enter the REPL."""
    if ctx.invoked_subcommand is not None:
        return

    state = gather_runtime_state()
    console = Console(legacy_windows=False)
    console.print(render_splash(state))

    if not sys.stdin.isatty():
        # Headless / piped invocation (CI, smoke tests, `echo … | qrush`).
        # prompt_toolkit demands a real terminal, so we render the splash
        # and exit with status 0 instead of crashing.
        raise typer.Exit(0)

    cwd_label = _format_cwd_for_toolbar(state)
    raise typer.Exit(run_repl(model=state.model, cwd_label=cwd_label))


def _format_cwd_for_toolbar(state: SplashState) -> str:
    """Mirror splash._format_cwd without creating an import cycle."""
    from pathlib import Path

    cwd = state.cwd or Path.cwd()
    try:
        rel = cwd.resolve().relative_to(Path.home())
        return f"~/{rel.as_posix()}" if rel.parts else "~"
    except ValueError:
        return cwd.as_posix()


def main() -> None:
    app()
