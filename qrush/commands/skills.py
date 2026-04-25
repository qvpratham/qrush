"""Skill commands: list / open / add.

Both interactive (``/skills list``) and Typer subcommand
(``qrush skills list``) forms call into the same handlers in this module,
so behaviour stays in lock-step regardless of entry path.

``add`` lands in Task 11 and is registered there.
"""

from __future__ import annotations

import contextlib
from pathlib import Path

import frontmatter
import typer
from rich.markdown import Markdown
from rich.style import Style
from rich.table import Table

from qrush.core.content import Skill, find_skill, load_skills
from qrush.core.harness import Harness, Scope, resolve_path
from qrush.core.selector import SelectorError, from_flags, pick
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


def add_skill(
    name: str,
    *,
    scope: Scope | None = None,
    harness: Harness | None = None,
    force: bool = False,
) -> Path:
    """Install a skill into the chosen harness path.

    The skill's full markdown — frontmatter + body — is written verbatim
    so consumers (Claude Code, Copilot) see the same metadata they'd see
    inside the qrush image. Returns the destination path.

    Raises ``typer.Exit(1)`` for unknown skills, missing-overwrite
    confirmation, or selector validation errors. Callers running inside
    the REPL should wrap the call in ``contextlib.suppress(typer.Exit)``.
    """
    console = shared_console()
    skill = find_skill(name)
    if skill is None:
        console.print(f"[red]no skill named[/] [accent]{name}[/]")
        raise typer.Exit(1)

    final_scope, final_harness = pick(scope=scope, harness=harness)
    target = resolve_path("skill", skill.name, final_scope, final_harness)

    if target.exists() and not force:
        console.print(
            f"[yellow]{target}[/] already exists. Re-run with [accent]--force[/] to overwrite."
        )
        raise typer.Exit(1)

    target.parent.mkdir(parents=True, exist_ok=True)
    # Re-serialise the frontmatter + body so the on-disk file always has a
    # well-formed header even if the source markdown was missing trailing
    # newlines or had drifting key order.
    post = frontmatter.Post(skill.body, name=skill.name, description=skill.description)
    target.write_text(frontmatter.dumps(post) + "\n", encoding="utf-8")

    console.print(f"[green]✓[/] wrote [accent]{target}[/]")
    if final_scope == "global" and final_harness == "copilot":
        _print_copilot_global_hint(target)
    return target


def _print_copilot_global_hint(target: Path) -> None:
    """Sprint doc §9 footnote: VS Code has no clean global instructions
    file path, so we tell the user how to wire it manually."""
    console = shared_console()
    console.print(
        "[faint]ⓘ[/] To enable globally, add to VS Code settings:\n"
        '  "github.copilot.chat.codeGeneration.instructions": [\n'
        f'    {{ "file": "{target}" }}\n'
        "  ]"
    )


# ─── Typer subcommands (qrush skills …) ──────────────────────────────


@app.command("list")
def cli_list() -> None:
    """List skills baked into the image."""
    list_skills()


@app.command("open")
def cli_open(name: str = typer.Argument(..., help="Skill name to render.")) -> None:
    """Print a skill's markdown body."""
    open_skill(name)


@app.command("add")
def cli_add(
    name: str = typer.Argument(..., help="Skill name to install."),
    scope: str | None = typer.Option(
        None, "--scope", help="project | global. Skips the picker if set."
    ),
    harness: str | None = typer.Option(
        None, "--harness", help="claude | copilot. Skips the picker if set."
    ),
    force: bool = typer.Option(False, "--force", help="Overwrite if the target exists."),
) -> None:
    """Install a skill into the chosen harness path."""
    try:
        scope_v, harness_v = from_flags(scope, harness)
    except SelectorError as exc:
        shared_console().print(f"[red]{exc}[/]")
        raise typer.Exit(2) from exc
    add_skill(name, scope=scope_v, harness=harness_v, force=force)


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
        if not rest:
            console.print("[faint]usage:[/] /skills add <name>")
            return CommandResult()
        with contextlib.suppress(typer.Exit):
            add_skill(rest[0])
        return CommandResult()

    console.print(f"[red]unknown /skills subcommand:[/] {subcmd}")
    return CommandResult()


# Register the slash handler at import time, replacing the placeholder
# stub that ui/repl.py installed.
register("skills", slash_handler)
