"""``qrush setup`` — write the shell wrapper function into the user's rc file.

The wrapper bind-mounts the project cwd at ``/workspace`` and the
developer's host home at ``/host-home``, then passes ``QRUSH_HOST_HOME``
(so global-scope writes land in the right place) and ``QRUSH_HOST_PWD``
(so ``${workspace}`` substitution gets the host path, not the
container's ``/workspace``).

The home is mounted whole rather than scoped to ``~/.claude`` and
``~/.qvantel`` because the global Claude MCP config lives at
``~/.claude.json`` (a *sibling* of ``~/.claude/``, not a child) and
can't be reached from a ``~/.claude``-scoped mount. Container code is
trusted; the trade-off is acceptable.

The block is delimited by ``# >>> qrush >>>`` / ``# <<< qrush <<<`` so
re-running ``qrush setup`` is idempotent (it replaces the existing block
in-place rather than appending a duplicate).
"""

from __future__ import annotations

import os
import re
from pathlib import Path

import typer

from qrush.ui.repl import shared_console

app = typer.Typer(name="setup", help="Wire qrush into your shell rc file.")


_BLOCK_START = "# >>> qrush >>>"
_BLOCK_END = "# <<< qrush <<<"
_BLOCK_RE = re.compile(
    rf"{re.escape(_BLOCK_START)}.*?{re.escape(_BLOCK_END)}\n?",
    flags=re.DOTALL,
)

_DEFAULT_IMAGE = "ghcr.io/qvpratham/qrush:latest"


def _shell_block(image: str) -> str:
    """The bash/zsh function the user invokes as ``qrush ...``.

    ``MSYS_NO_PATHCONV=1`` is required for Git Bash on Windows: without
    it, the MSYS path-conversion shim translates the container target
    ``/workspace`` into a Windows path before docker sees it, and the
    bind mount silently falls back to an anonymous volume. The variable
    is ignored on macOS, Linux, and WSL, so a single wrapper covers
    every platform.
    """
    return f"""\
{_BLOCK_START}
qrush() {{
  MSYS_NO_PATHCONV=1 docker run -it --rm \\
    -v "$(pwd)":/workspace \\
    -v "$HOME":/host-home \\
    -e QRUSH_HOST_HOME=/host-home \\
    -e QRUSH_HOST_PWD="$(pwd)" \\
    {image} "$@"
}}
{_BLOCK_END}
"""


def _fish_block(image: str) -> str:
    """fish-shell port of the same wrapper."""
    return f"""\
{_BLOCK_START}
function qrush
    docker run -it --rm \\
        -v (pwd):/workspace \\
        -v $HOME:/host-home \\
        -e QRUSH_HOST_HOME=/host-home \\
        -e QRUSH_HOST_PWD=(pwd) \\
        {image} $argv
end
{_BLOCK_END}
"""


def detect_rc(shell: str | None) -> tuple[Path, str]:
    """Return ``(rc_path, flavour)`` for the active shell.

    Defaults to bash when ``$SHELL`` is unset (typical Docker minimal images).
    """
    name = (shell or "").rsplit("/", 1)[-1].lower() or "bash"
    home = Path.home()
    if "zsh" in name:
        return home / ".zshrc", "posix"
    if "fish" in name:
        return home / ".config" / "fish" / "config.fish", "fish"
    return home / ".bashrc", "posix"


def write_setup(image: str, rc_path: Path, flavour: str) -> bool:
    """Insert (or replace) the qrush wrapper block in ``rc_path``.

    Returns ``True`` if a previous block was replaced, ``False`` for a
    fresh install. Creates the file (and any missing parents) when
    absent.
    """
    block = _fish_block(image) if flavour == "fish" else _shell_block(image)
    existing = rc_path.read_text(encoding="utf-8") if rc_path.exists() else ""

    replaced = bool(_BLOCK_RE.search(existing))
    if replaced:
        new_text = _BLOCK_RE.sub(block, existing, count=1)
    else:
        # Append with a leading blank line if the file is non-empty.
        prefix = "" if not existing or existing.endswith("\n\n") else "\n"
        new_text = f"{existing}{prefix}{block}"

    rc_path.parent.mkdir(parents=True, exist_ok=True)
    rc_path.write_text(new_text, encoding="utf-8")
    return replaced


@app.callback(invoke_without_command=True)
def setup(
    image: str = typer.Option(_DEFAULT_IMAGE, "--image", help="Docker image to wrap."),
    rc: str | None = typer.Option(None, "--rc", help="Override target rc file path."),
    flavour: str | None = typer.Option(None, "--flavour", help="posix | fish (default: detected)."),
) -> None:
    """Append (or refresh) the qrush wrapper function in your shell rc."""
    rc_path: Path
    if rc is None:
        rc_path, detected_flavour = detect_rc(os.environ.get("SHELL"))
        flavour = flavour or detected_flavour
    else:
        rc_path = Path(rc)
        flavour = flavour or ("fish" if rc_path.name.endswith(".fish") else "posix")

    replaced = write_setup(image, rc_path, flavour)
    console = shared_console()
    verb = "replaced" if replaced else "appended"
    console.print(f"[green]✓[/] {verb} qrush wrapper in [accent]{rc_path}[/]")
    console.print(
        f"[faint]open a new shell (or `source {rc_path}`) to use it[/]"
    )
