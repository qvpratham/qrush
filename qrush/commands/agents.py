"""Agent commands: list / open / add.

Mirrors ``commands/skills.py`` exactly — the only difference is which
loader the handler reaches for. ``add`` is wired in Task 11.
"""

from __future__ import annotations

import contextlib
from pathlib import Path

import frontmatter
import typer
from rich.markdown import Markdown
from rich.style import Style
from rich.table import Table

from qrush.core.content import Agent, find_agent, load_agents
from qrush.core.harness import Harness, Scope, resolve_path
from qrush.core.selector import SelectorError, from_flags, pick
from qrush.ui.repl import CommandResult, register, shared_console
from qrush.ui.theme import S_ACCENT, S_DIM, S_FAINT, S_TEXT

app = typer.Typer(name="agents", help="List, open, and install agents.", no_args_is_help=True)


def list_agents() -> None:
    agents = load_agents()
    console = shared_console()
    if not agents:
        console.print("[faint]no agents baked into this image[/]")
        return
    table = Table.grid(padding=(0, 2, 0, 0))
    table.add_column(style=S_ACCENT, no_wrap=True)
    table.add_column(style=S_DIM)
    for agent in agents:
        table.add_row(agent.name, agent.description)
    console.print(table)


def open_agent(name: str) -> None:
    agent = find_agent(name)
    console = shared_console()
    if agent is None:
        console.print(f"[red]no agent named[/] [accent]{name}[/]")
        raise typer.Exit(1)
    _print_agent(agent)


def _print_agent(agent: Agent) -> None:
    console = shared_console()
    console.print()
    console.print(agent.name, style=S_TEXT + Style(bold=True))
    console.print(agent.description, style=S_FAINT)
    console.print()
    console.print(Markdown(agent.body))


def add_agent(
    name: str,
    *,
    scope: Scope | None = None,
    harness: Harness | None = None,
    force: bool = False,
) -> Path:
    """Install an agent into the chosen harness path."""
    console = shared_console()
    agent = find_agent(name)
    if agent is None:
        console.print(f"[red]no agent named[/] [accent]{name}[/]")
        raise typer.Exit(1)

    final_scope, final_harness = pick(scope=scope, harness=harness)
    target = resolve_path("agent", agent.name, final_scope, final_harness)

    if target.exists() and not force:
        console.print(
            f"[yellow]{target}[/] already exists. Re-run with [accent]--force[/] to overwrite."
        )
        raise typer.Exit(1)

    target.parent.mkdir(parents=True, exist_ok=True)
    post = frontmatter.Post(agent.body, name=agent.name, description=agent.description)
    target.write_text(frontmatter.dumps(post) + "\n", encoding="utf-8")

    console.print(f"[green]✓[/] wrote [accent]{target}[/]")
    if final_scope == "global" and final_harness == "copilot":
        _print_copilot_global_hint(target)
    return target


def _print_copilot_global_hint(target: Path) -> None:
    console = shared_console()
    console.print(
        "[faint]ⓘ[/] To enable globally, add to VS Code settings:\n"
        '  "github.copilot.chat.codeGeneration.instructions": [\n'
        f'    {{ "file": "{target}" }}\n'
        "  ]"
    )


@app.command("list")
def cli_list() -> None:
    """List agents baked into the image."""
    list_agents()


@app.command("open")
def cli_open(name: str = typer.Argument(..., help="Agent name to render.")) -> None:
    """Print an agent's markdown body."""
    open_agent(name)


@app.command("add")
def cli_add(
    name: str = typer.Argument(..., help="Agent name to install."),
    scope: str | None = typer.Option(
        None, "--scope", help="project | global. Skips the picker if set."
    ),
    harness: str | None = typer.Option(
        None, "--harness", help="claude | copilot. Skips the picker if set."
    ),
    force: bool = typer.Option(False, "--force", help="Overwrite if the target exists."),
) -> None:
    """Install an agent into the chosen harness path."""
    try:
        scope_v, harness_v = from_flags(scope, harness)
    except SelectorError as exc:
        shared_console().print(f"[red]{exc}[/]")
        raise typer.Exit(2) from exc
    add_agent(name, scope=scope_v, harness=harness_v, force=force)


def slash_handler(args: list[str]) -> CommandResult:
    """Dispatch ``/agents <subcommand> <args>`` lines."""
    console = shared_console()
    if not args:
        console.print("[faint]usage:[/] /agents list | open <name> | add <name>")
        return CommandResult()

    subcmd, *rest = args
    if subcmd == "list":
        list_agents()
        return CommandResult()
    if subcmd == "open":
        if not rest:
            console.print("[faint]usage:[/] /agents open <name>")
            return CommandResult()
        with contextlib.suppress(typer.Exit):
            open_agent(rest[0])
        return CommandResult()
    if subcmd == "add":
        if not rest:
            console.print("[faint]usage:[/] /agents add <name>")
            return CommandResult()
        with contextlib.suppress(typer.Exit):
            add_agent(rest[0])
        return CommandResult()

    console.print(f"[red]unknown /agents subcommand:[/] {subcmd}")
    return CommandResult()


register("agents", slash_handler)
