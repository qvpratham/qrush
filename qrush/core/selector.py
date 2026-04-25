"""Two-question scope + harness picker.

Used by ``add`` (skills, agents) and ``serve`` (mcp). The default is
project + claude — sprint doc §8 says that's the most common Qvantel
flow. Callers that already know both answers (CLI flags) skip the
prompt via :func:`from_flags`.

Implementation note: ``prompt_toolkit.shortcuts.radiolist_dialog`` opens
a full-screen overlay, which is too heavy for a two-question picker
inside an existing REPL session. We hand-roll a simple inline numbered
prompt instead — arrow keys *would* be nicer, but typing ``1`` or
``2`` is fast enough and works in pipes/CI without TTY hacks.
"""

from __future__ import annotations

import sys
from typing import TextIO, cast

from qrush.core.harness import VALID_HARNESSES, VALID_SCOPES, Harness, Scope


class SelectorError(Exception):
    """Raised when an explicit flag value isn't one of the documented options."""


def from_flags(scope: str | None, harness: str | None) -> tuple[Scope | None, Harness | None]:
    """Validate optional CLI flags. Returns ``None`` for any flag that wasn't passed."""
    parsed_scope: Scope | None = None
    parsed_harness: Harness | None = None
    if scope is not None:
        if scope not in VALID_SCOPES:
            raise SelectorError(f"--scope must be one of {VALID_SCOPES}, got {scope!r}")
        parsed_scope = scope  # type: ignore[assignment]
    if harness is not None:
        if harness not in VALID_HARNESSES:
            raise SelectorError(f"--harness must be one of {VALID_HARNESSES}, got {harness!r}")
        parsed_harness = harness  # type: ignore[assignment]
    return parsed_scope, parsed_harness


def pick(
    *,
    default_scope: Scope = "project",
    default_harness: Harness = "claude",
    scope: Scope | None = None,
    harness: Harness | None = None,
    in_stream: TextIO | None = None,
    out_stream: TextIO | None = None,
) -> tuple[Scope, Harness]:
    """Prompt the user for any unresolved (scope, harness) values.

    Parameters
    ----------
    default_scope, default_harness:
        Used when the user just hits Enter at the prompt.
    scope, harness:
        Pre-supplied (typically from CLI flags). If both are non-None,
        no prompts are emitted.
    """
    in_s: TextIO = in_stream if in_stream is not None else sys.stdin
    out_s: TextIO = out_stream if out_stream is not None else sys.stdout

    final_scope: Scope = scope or cast(
        Scope,
        _ask_one(
            question="Where should this go?",
            options=(
                ("project", "Project (./)"),
                ("global", "Global (~/)"),
            ),
            default=default_scope,
            in_stream=in_s,
            out_stream=out_s,
        ),
    )

    final_harness: Harness = harness or cast(
        Harness,
        _ask_one(
            question="Which harness?",
            options=(
                ("claude", "Claude Code"),
                ("copilot", "GitHub Copilot"),
            ),
            default=default_harness,
            in_stream=in_s,
            out_stream=out_s,
        ),
    )

    return final_scope, final_harness


def _ask_one(
    *,
    question: str,
    options: tuple[tuple[str, str], ...],
    default: str,
    in_stream: TextIO,
    out_stream: TextIO,
) -> str:
    """Render a numbered choice and return the chosen value (str).

    Reading is done with ``input``-style ``readline`` to behave well in
    pipes; an EOF (e.g. test stub feeding nothing) returns the default.
    """
    keys = [k for k, _ in options]
    if default not in keys:
        raise ValueError(f"default {default!r} not in option keys {keys}")
    default_idx = keys.index(default) + 1

    out_stream.write(f"\n  {question}\n")
    for idx, (key, label) in enumerate(options, start=1):
        marker = ">" if key == default else " "
        out_stream.write(f"  {marker} [{idx}] {label}\n")
    out_stream.write(f"  Enter for default [{default_idx}]: ")
    out_stream.flush()

    raw = in_stream.readline().strip()
    if not raw:
        return default

    try:
        choice = int(raw)
    except ValueError as exc:
        raise SelectorError(f"expected a number 1..{len(options)}, got {raw!r}") from exc

    if not 1 <= choice <= len(options):
        raise SelectorError(f"choice {choice} out of range 1..{len(options)}")
    return keys[choice - 1]
