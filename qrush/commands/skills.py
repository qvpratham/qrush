"""Skill commands: list / open / add.

Both interactive (``/skills list``) and Typer subcommand
(``qrush skills list``) forms call into the same handlers in this module,
so behaviour stays in lock-step regardless of entry path.

``add`` lands in Task 11 and is registered there.
"""

from __future__ import annotations

import contextlib

import typer
from rich.markdown import Markdown
from rich.style import Style
from rich.table import Table

from qrush.core.content import Skill, find_skill, load_skills
from qrush.ui.repl import CommandResult, register, shared_console
from qrush.ui.theme import S_ACCENT, S_DIM, S_FAINT, S_TEXT

app = typer.Typer(name="skills", help="List, open, and install skills.", no_args_is_help=True)


# ─── shared core (used by both Typer + slash) ────────────────────────


def list_skills() -> None:
    """Render every baked-in skill as a two-column table."""
    skills = load_skills()
    console = shared_console()
    if not skills:
        console.print("[faint]no skills baked into this image[/]")
        return
    table = Table.grid(padding=(0, 2, 0, 0))
    table.add_column(style=S_ACCENT, no_wrap=True)
    table.add_column(style=S_DIM)
    for skill in skills:
        table.add_row(skill.name, skill.description)
    console.print(table)


def open_skill(name: str) -> None:
    """Render a skill's body via Rich's Markdown formatter."""
    skill = find_skill(name)
    console = shared_console()
    if skill is None:
        console.print(f"[red]no skill named[/] [accent]{name}[/]")
        raise typer.Exit(1)
    _print_skill(skill)


def _print_skill(skill: Skill) -> None:
    console = shared_console()
    console.print()
    console.print(skill.name, style=S_TEXT + Style(bold=True))
    console.print(skill.description, style=S_FAINT)
    console.print()
    console.print(Markdown(skill.body))


# ─── Typer subcommands (qrush skills …) ──────────────────────────────


@app.command("list")
def cli_list() -> None:
    """List skills baked into the image."""
    list_skills()


@app.command("open")
def cli_open(name: str = typer.Argument(..., help="Skill name to render.")) -> None:
    """Print a skill's markdown body."""
    open_skill(name)


# ─── slash dispatch (/skills …) ──────────────────────────────────────


def slash_handler(args: list[str]) -> CommandResult:
    """Dispatch ``/skills <subcommand> <args>`` lines."""
    console = shared_console()
    if not args:
        console.print("[faint]usage:[/] /skills list | open <name> | add <name>")
        return CommandResult()

    subcmd, *rest = args
    if subcmd == "list":
        list_skills()
        return CommandResult()
    if subcmd == "open":
        if not rest:
            console.print("[faint]usage:[/] /skills open <name>")
            return CommandResult()
        with contextlib.suppress(typer.Exit):
            open_skill(rest[0])
        return CommandResult()
    if subcmd == "add":
        # Wired in Task 11; until then, the placeholder from repl.py
        # has been overwritten by us, so we need to print a hint here.
        console.print("[yellow]/skills add[/] not wired until Task 11.")
        return CommandResult()

    console.print(f"[red]unknown /skills subcommand:[/] {subcmd}")
    return CommandResult()


# Register the slash handler at import time, replacing the placeholder
# stub that ui/repl.py installed.
register("skills", slash_handler)
