"""Typer root + interactive launcher."""

from __future__ import annotations

import typer

from qrush import __version__

app = typer.Typer(
    name="qrush",
    help="Qvantel runtime CLI — skills, agents, and MCP servers.",
    no_args_is_help=False,
    add_completion=False,
)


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
    """Entry point: with no subcommand, launch the interactive REPL."""
    if ctx.invoked_subcommand is not None:
        return
    # REPL launcher arrives in Task 7; for now, print a placeholder.
    typer.echo("qrush REPL not yet implemented (Task 7).")


def main() -> None:
    app()
