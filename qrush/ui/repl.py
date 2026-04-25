"""Interactive REPL: prompt_toolkit composer + slash dispatcher.

The REPL is what runs after the splash on ``qrush`` with no subcommand.
It exposes a single line composer with the ``›`` prompt in accent blue
and dispatches ``/<cmd> <args...>`` lines to a handler table. The same
handlers are bound to Typer subcommands (so ``qrush skills list`` and
``/skills list`` go through the same code), wired in
``commands/skills.py`` and friends.

Sprint 1 surfaces (per sprint doc §8):

* ``/skills list | open <name> | add <name>``   — Tasks 8 + 11
* ``/agents list | open <name> | add <name>``   — Tasks 8 + 11
* ``/mcp    list | serve <name>``               — Task 12
* ``/help``                                     — this module
* ``/exit`` / ``/quit`` / Ctrl+D                — this module

Anything else lands at :func:`_handle_unknown` which prints a hint and
keeps the REPL alive.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from prompt_toolkit import PromptSession
from prompt_toolkit.formatted_text import FormattedText
from prompt_toolkit.styles import Style as PtStyle
from rich.console import Console
from rich.theme import Theme

from qrush.ui.theme import ACCENT, DIM, FAINT, GREEN, S_ACCENT, S_DIM, S_FAINT, S_TEXT, TEXT

if TYPE_CHECKING:  # avoid runtime import cycle when commands import back into the REPL
    pass


@dataclass(frozen=True, slots=True)
class CommandResult:
    """What a slash handler returns to the dispatcher."""

    exit_repl: bool = False


HandlerFn = Callable[[list[str]], CommandResult]


# ─── handler registry ───────────────────────────────────────────────


_HANDLERS: dict[str, HandlerFn] = {}


def register(command: str, handler: HandlerFn) -> None:
    """Register or replace a slash command handler.

    ``command`` is the slash-stripped name (``"skills"``, not
    ``"/skills"``). Late binding by Tasks 8/11/12 happens here.
    """
    _HANDLERS[command] = handler


def registered_commands() -> tuple[str, ...]:
    return tuple(sorted(_HANDLERS))


def get_handler(command: str) -> HandlerFn | None:
    """Return the registered handler for ``command``, or ``None`` if not registered."""
    return _HANDLERS.get(command)


def shared_console() -> Console:
    """Public alias for the lazy Rich console with our theme registered."""
    return _console()


# ─── built-in handlers ──────────────────────────────────────────────


def _handle_help(_args: list[str]) -> CommandResult:
    console = _console()
    console.print()
    console.print("Slash commands:", style=S_TEXT)
    rows = [
        ("/skills list", "list skills baked into the image"),
        ("/skills open <name>", "render a skill's body"),
        ("/skills add <name>", "install a skill into a harness"),
        ("/agents list", "list available agents"),
        ("/agents open <name>", "render an agent's body"),
        ("/agents add <name>", "install an agent into a harness"),
        ("/mcp list", "list MCP servers from the registry"),
        ("/mcp serve <name>", "install an MCP server into a harness"),
        ("/help", "this reference"),
        ("/exit, /quit, Ctrl+D", "leave the REPL"),
    ]
    width = max(len(cmd) for cmd, _ in rows)
    for cmd, desc in rows:
        console.print(f"  [accent]{cmd.ljust(width)}[/]  [dim]{desc}[/]")
    console.print()
    return CommandResult()


def _handle_exit(_args: list[str]) -> CommandResult:
    return CommandResult(exit_repl=True)


def _handle_unknown(command: str) -> HandlerFn:
    def handler(_args: list[str]) -> CommandResult:
        console = _console()
        console.print(
            f"[red]unknown command:[/] /{command}    type [accent]/help[/] for the command list"
        )
        return CommandResult()

    return handler


def _handle_not_implemented(command: str) -> HandlerFn:
    """Placeholder for slash commands whose implementation lands in a later task."""

    def handler(_args: list[str]) -> CommandResult:
        console = _console()
        console.print(
            f"[yellow]/{command}[/] not implemented yet — wired in a later task."
        )
        return CommandResult()

    return handler


# Register built-ins. Tasks 8/11/12 will overwrite the not-implemented stubs.
register("help", _handle_help)
register("exit", _handle_exit)
register("quit", _handle_exit)
register("skills", _handle_not_implemented("skills"))
register("agents", _handle_not_implemented("agents"))
register("mcp", _handle_not_implemented("mcp"))


# ─── dispatcher ─────────────────────────────────────────────────────


def dispatch(line: str) -> CommandResult:
    """Parse a single REPL line and run the matching handler.

    Lines that don't start with ``/`` are echoed back as a hint and
    treated as no-ops — Sprint 1 doesn't have an LLM to send free-form
    questions to. That's a Sprint 3 concern.
    """
    stripped = line.strip()
    if not stripped:
        return CommandResult()

    if not stripped.startswith("/"):
        console = _console()
        console.print(
            "[faint]free-form input ignored in Sprint 1 — type [accent]/help[/] to see commands[/]"
        )
        return CommandResult()

    parts = stripped.lstrip("/").split()
    if not parts:
        return CommandResult()

    name, *args = parts
    handler = _HANDLERS.get(name) or _handle_unknown(name)
    return handler(args)


# ─── prompt loop ────────────────────────────────────────────────────


def _prompt_style() -> PtStyle:
    """prompt_toolkit style: accent prompt char, faint placeholder."""
    return PtStyle.from_dict(
        {
            "prompt": f"{ACCENT} bold",
            "placeholder": f"{FAINT}",
            "bottom-toolbar": f"{DIM} bg:default",
            "bottom-cwd": f"{DIM}",
            "bottom-cmds": f"{DIM}",
            "bottom-dot": f"{GREEN}",
            "bottom-model": f"{DIM}",
        }
    )


def _bottom_toolbar(model: str, cwd_label: str) -> FormattedText:
    """Status row beneath the composer."""
    bar_commands = "/skills /agents /mcp /run /help"
    return FormattedText(
        [
            ("class:bottom-cwd", f" {cwd_label} "),
            ("class:bottom-toolbar", "│"),
            ("class:bottom-cmds", f" {bar_commands} "),
            ("", "  "),
            ("class:bottom-dot", "● "),
            ("class:bottom-model", model),
        ]
    )


def run_repl(model: str, cwd_label: str) -> int:
    """Enter the prompt loop. Returns the exit code for the parent process."""
    session: PromptSession[str] = PromptSession(style=_prompt_style())
    while True:
        try:
            line = session.prompt(
                FormattedText([("class:prompt", "› ")]),
                bottom_toolbar=lambda: _bottom_toolbar(model, cwd_label),
            )
        except KeyboardInterrupt:
            # Ctrl+C — sprint doc §8 'exit / quit / Ctrl+D leave the REPL'.
            # Ctrl+C interrupts the current line; treat as just clearing input.
            continue
        except EOFError:
            # Ctrl+D — exit cleanly with code 0.
            break

        result = dispatch(line)
        if result.exit_repl:
            break
    return 0


# ─── shared console ─────────────────────────────────────────────────


_console_singleton: Console | None = None


def _console() -> Console:
    """Lazy Rich console with our theme styles registered.

    A single console object is reused so output ordering stays stable
    across handler calls. ``legacy_windows=False`` matches splash.py: we
    rely on the UTF-8 stdio reconfigure done in ``qrush/__init__.py``.
    """
    global _console_singleton
    if _console_singleton is None:
        _console_singleton = Console(legacy_windows=False)
        _console_singleton.push_theme(_rich_theme())
    return _console_singleton


def _rich_theme() -> Theme:
    """Rich theme mapping short names to our hex tokens for f-string markup."""
    return Theme(
        {
            "accent": str(S_ACCENT),
            "dim": str(S_DIM),
            "faint": str(S_FAINT),
            "text": str(S_TEXT),
            "red": "red",
            "yellow": "yellow",
        }
    )


# Reference unused theme tokens to keep them visible to downstream callers.
_ = (TEXT,)
