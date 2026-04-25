"""02g VΛ Mark splash renderer.

Composes the splash exactly once at qrush startup. The layout mirrors
``cli/banner-logos.jsx`` → ``MBanner_VAMark`` from the design bundle:

::

    $ qrush

    VΛ-mark    qrush
               A QVANTEL RUNTIME
               Qvantel Agent Runtime · v0.1.0

               model    azure · gpt-4o standard
               skills   N baked into image
               agents   N stateless · stateful · specialist
               mcp      N active   <names>

    /skills  push skills to project    /agents  list and add agents
    /mcp     manage MCP servers        /help    full command reference

    ┌──────────────────────────────────────────────────────────┐
    │ ›  Type a command, ask a question, or paste a Jira link  │
    ├──────────────────────────────────────────────────────────┤
    │ ~/cwd  │  /skills /agents /mcp /run /help    ● model     │
    └──────────────────────────────────────────────────────────┘

Width-aware fallbacks (sprint doc §7):

* ``<80 cols`` — collapse the slash grid to a single column.
* ``<60 cols`` — drop the ``A QVANTEL RUNTIME`` tagline.
* ``<40 cols`` — hide the VΛ mark entirely.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from rich.box import ROUNDED
from rich.columns import Columns
from rich.console import Console, Group, RenderableType
from rich.padding import Padding
from rich.panel import Panel
from rich.rule import Rule
from rich.table import Table
from rich.text import Text

from qrush import __version__
from qrush.core.content import load_agents, load_skills
from qrush.core.registry import load_registry
from qrush.ui.glyphs import va_mark, wordmark
from qrush.ui.theme import (
    ACCENT,
    BORDER,
    DIM,
    FAINT,
    GREEN,
    QVANTEL,
    S_ACCENT,
    S_DIM,
    S_FAINT,
    S_GREEN,
    S_TEXT,
)


@dataclass(frozen=True, slots=True)
class SplashState:
    """State rendered into the splash. All fields read at boot time."""

    model: str = "azure · gpt-4o standard"
    skills_count: int = 0
    agents_count: int = 0
    mcp_total: int = 0
    mcp_active: int = 0
    mcp_active_names: tuple[str, ...] = ()
    cwd: Path | None = None


# Slash commands shown in the splash grid. (Bottom-bar list is separate so
# the splash and the prompt status row can drift independently.)
_SLASH_COMMANDS: tuple[tuple[str, str], ...] = (
    ("/skills", "push skills to project"),
    ("/agents", "list and add agents"),
    ("/mcp", "manage MCP servers"),
    ("/help", "full command reference"),
)

_BOTTOM_BAR_COMMANDS = "/skills /agents /mcp /run /help"


def _shell_echo() -> Text:
    """The dim ``$ qrush`` line that opens the splash."""
    return Text("$ qrush", style=S_FAINT)


def _wordmark_block(state: SplashState, width: int) -> RenderableType:
    """Right column of the header: wordmark, tagline, subtitle, kv-table."""
    parts: list[RenderableType] = [wordmark()]
    if width >= 60:
        # Letter-spacing simulated via spaces between every character.
        tagline = Text(" ".join("A QVANTEL RUNTIME"), style=S_FAINT)
        parts.append(Padding(tagline, (1, 0, 0, 0)))
    subtitle = Text.assemble(
        ("Qvantel Agent Runtime", S_DIM),
        ("  ·  ", S_FAINT),
        (f"v{__version__}", S_FAINT),
    )
    parts.append(subtitle)
    parts.append(Padding(_kv_table(state), (1, 0, 0, 0)))
    return Group(*parts)


def _kv_table(state: SplashState) -> Table:
    """The four-row label/value table under the wordmark."""
    table = Table.grid(padding=(0, 2, 0, 0), expand=False)
    table.add_column(width=8, no_wrap=True)
    table.add_column(no_wrap=False)

    table.add_row(Text("model", style=S_FAINT), _model_cell(state))
    table.add_row(Text("skills", style=S_FAINT), _skills_cell(state))
    table.add_row(Text("agents", style=S_FAINT), _agents_cell(state))
    table.add_row(Text("mcp", style=S_FAINT), _mcp_cell(state))
    return table


def _model_cell(state: SplashState) -> Text:
    # Render "azure · gpt-4o" in TEXT, " standard" in FAINT — matches the
    # design's emphasis pattern (primary value bright, qualifier dim).
    head, _, qualifier = state.model.rpartition(" ")
    if head and qualifier:
        return Text.assemble((head, S_TEXT), (" ", S_TEXT), (qualifier, S_FAINT))
    return Text(state.model, style=S_TEXT)


def _skills_cell(state: SplashState) -> Text:
    return Text.assemble(
        (f"{state.skills_count}", S_TEXT),
        ("  ", S_TEXT),
        ("baked into image", S_FAINT),
    )


def _agents_cell(state: SplashState) -> Text:
    return Text.assemble(
        (f"{state.agents_count}", S_TEXT),
        ("  ", S_TEXT),
        ("stateless · stateful · specialist", S_FAINT),
    )


def _mcp_cell(state: SplashState) -> Text:
    """``mcp`` row. Active count + names in green (or all-faint if zero)."""
    if state.mcp_active == 0:
        return Text.assemble(
            (f"{state.mcp_total}", S_FAINT),
            ("  ", S_FAINT),
            ("registered", S_FAINT),
        )
    names = ", ".join(state.mcp_active_names) if state.mcp_active_names else ""
    text = Text.assemble(
        (f"{state.mcp_active}", S_GREEN),
        (" active", S_GREEN),
    )
    if names:
        text.append("  ", style=S_FAINT)
        text.append(names, style=S_FAINT)
    return text


def _slash_grid(width: int) -> RenderableType:
    """Two-column grid of slash commands. Single column when width<80."""
    cells: list[Text] = []
    for cmd, desc in _SLASH_COMMANDS:
        cells.append(
            Text.assemble(
                (cmd.ljust(9), S_ACCENT),
                ("  ", S_DIM),
                (desc, S_DIM),
            )
        )
    if width < 80:
        return Group(*cells)
    # Two-column layout: rearrange [0,1,2,3] → row1=[0,1], row2=[2,3].
    table = Table.grid(padding=(0, 6, 0, 0), expand=False)
    table.add_column(no_wrap=True)
    table.add_column(no_wrap=True)
    table.add_row(cells[0], cells[1])
    table.add_row(cells[2], cells[3])
    return table


def _composer(state: SplashState, width: int) -> RenderableType:
    """The bordered composer at the bottom of the splash.

    This is a static *preview* of the prompt. The interactive composer
    arrives in Task 7 (``ui/repl.py``); we want the splash to look
    visually complete on first paint, before the REPL takes over.
    """
    placeholder = Text.assemble(
        ("›  ", S_ACCENT),
        ("Type a command, ask a question, or paste a Jira link", S_FAINT),
    )

    cwd_label = _format_cwd(state.cwd or Path.cwd())
    bottom = Table.grid(padding=(0, 1, 0, 0), expand=True)
    bottom.add_column(no_wrap=True)
    bottom.add_column(no_wrap=True)
    bottom.add_column(no_wrap=True)
    bottom.add_column(justify="right", no_wrap=True)
    bottom.add_row(
        Text(cwd_label, style=S_DIM),
        Text("│", style=S_FAINT),
        Text(_BOTTOM_BAR_COMMANDS, style=S_DIM),
        Text.assemble(("● ", S_GREEN), (state.model, S_DIM)),
    )

    body = Group(placeholder, Rule(style=f"{BORDER}"), bottom)
    return Panel(
        body,
        box=ROUNDED,
        border_style=f"{BORDER}",
        padding=(0, 1),
        width=width,
    )


def _format_cwd(cwd: Path) -> str:
    """Display the cwd as ``~/...`` when it lives under ``$HOME``."""
    try:
        rel = cwd.resolve().relative_to(Path.home())
        return f"~/{rel.as_posix()}" if rel.parts else "~"
    except ValueError:
        return cwd.as_posix()


def render_splash(state: SplashState, width: int | None = None) -> RenderableType:
    """Compose the full splash as a single Rich renderable."""
    if width is None:
        width = shutil.get_terminal_size((100, 24)).columns

    # Header row: VΛ mark on the left (>40 cols), wordmark stack on the right.
    header_parts: list[RenderableType] = []
    if width >= 40:
        header_parts.append(Padding(va_mark(), (0, 4, 0, 0)))
    header_parts.append(_wordmark_block(state, width))
    header = Columns(header_parts, expand=False, equal=False)

    blocks: list[RenderableType] = [
        _shell_echo(),
        Padding(header, (1, 0, 0, 0)),
        Padding(_slash_grid(width), (2, 0, 0, 0)),
        Padding(_composer(state, width), (2, 0, 0, 0)),
    ]
    return Group(*blocks)


def gather_runtime_state() -> SplashState:
    """Read live counts from the loaders for the splash header.

    ``mcp_active`` stays at 0 in Sprint 1 — install tracking lands in
    Sprint 2 alongside the lockfile. Until then, the registry only tells
    us how many servers are *available*.
    """
    skills_count = len(load_skills())
    agents_count = len(load_agents())
    registry = load_registry()
    mcp_total = len(registry.servers)
    return SplashState(
        skills_count=skills_count,
        agents_count=agents_count,
        mcp_total=mcp_total,
        mcp_active=0,
        mcp_active_names=(),
        cwd=Path.cwd(),
    )


def main() -> None:
    """``python -m qrush.ui.splash`` — render the splash to stdout."""
    # legacy_windows=False so Rich emits ANSI rather than Win32 calls; our
    # __init__ already reconfigured stdio to UTF-8.
    console = Console(legacy_windows=False)
    console.print(render_splash(gather_runtime_state()))


# Silence unused-import warnings for tokens kept for downstream callers /
# the future REPL implementation.
_ = (ACCENT, QVANTEL, GREEN, DIM, FAINT)


if __name__ == "__main__":
    main()
