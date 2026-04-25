"""Harness path resolver — the single source of truth for §9 of the sprint doc.

Every (kind, scope, harness) combination maps to exactly one filesystem
path. Callers must go through :func:`resolve_path`; nothing else in the
codebase should be hand-building these paths.

Inside the Docker container, ``Path.home()`` resolves to ``/root``, but
the developer's *real* home is mounted at ``/host-claude`` (for
``~/.claude/...`` writes) and ``/host-qvantel`` (for
``~/.qvantel/...`` writes). When the wrapper shell function passes
``QRUSH_HOST_HOME`` we honour it as the root of global-scope writes; the
fallback is ``Path.home()`` (correct for local development).
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

Scope = Literal["project", "global"]
Harness = Literal["claude", "copilot"]
Kind = Literal["skill", "agent", "mcp"]

VALID_SCOPES: tuple[Scope, ...] = ("project", "global")
VALID_HARNESSES: tuple[Harness, ...] = ("claude", "copilot")
VALID_KINDS: tuple[Kind, ...] = ("skill", "agent", "mcp")


def _global_home() -> Path:
    """Where ``~`` resolves for global-scope writes.

    See module docstring: inside the container, ``Path.home()`` is
    ``/root`` but the developer's real ``~/.claude`` lives at
    ``/host-claude``. The wrapper script passes ``QRUSH_HOST_HOME`` so we
    write to the right place in that case.
    """
    override = os.environ.get("QRUSH_HOST_HOME")
    if override:
        return Path(override)
    return Path.home()


def resolve_path(
    kind: Kind,
    name: str,
    scope: Scope,
    harness: Harness,
    *,
    cwd: Path | None = None,
) -> Path:
    """Resolve where a skill / agent / mcp config lands on disk.

    Maps every (kind, scope, harness) cell from sprint doc §9. ``cwd`` is
    injectable for tests; production callers leave it ``None`` and the
    real working directory is used.
    """
    if kind not in VALID_KINDS:
        raise ValueError(f"unknown kind: {kind!r} (expected one of {VALID_KINDS})")
    if scope not in VALID_SCOPES:
        raise ValueError(f"unknown scope: {scope!r} (expected one of {VALID_SCOPES})")
    if harness not in VALID_HARNESSES:
        raise ValueError(f"unknown harness: {harness!r} (expected one of {VALID_HARNESSES})")

    project_root = cwd or Path.cwd()
    home = _global_home()

    if kind == "skill":
        return _skill_path(name, scope, harness, project_root, home)
    if kind == "agent":
        return _agent_path(name, scope, harness, project_root, home)
    return _mcp_config_path(scope, harness, project_root, home)


def _skill_path(name: str, scope: Scope, harness: Harness, project: Path, home: Path) -> Path:
    if scope == "project" and harness == "claude":
        return project / ".claude" / "skills" / name / "SKILL.md"
    if scope == "project" and harness == "copilot":
        return project / ".github" / "instructions" / f"{name}.instructions.md"
    if scope == "global" and harness == "claude":
        return home / ".claude" / "skills" / name / "SKILL.md"
    # global + copilot — see sprint doc §9 note on Copilot global limits.
    return home / ".qvantel" / "copilot" / "instructions" / f"{name}.instructions.md"


def _agent_path(name: str, scope: Scope, harness: Harness, project: Path, home: Path) -> Path:
    if scope == "project" and harness == "claude":
        return project / ".claude" / "agents" / f"{name}.md"
    if scope == "project" and harness == "copilot":
        return project / ".github" / "instructions" / f"agent-{name}.instructions.md"
    if scope == "global" and harness == "claude":
        return home / ".claude" / "agents" / f"{name}.md"
    return home / ".qvantel" / "copilot" / "instructions" / f"agent-{name}.instructions.md"


def _mcp_config_path(scope: Scope, harness: Harness, project: Path, home: Path) -> Path:
    if scope == "project" and harness == "claude":
        return project / ".mcp.json"
    if scope == "project" and harness == "copilot":
        return project / ".vscode" / "mcp.json"
    if scope == "global" and harness == "claude":
        return home / ".claude.json"
    return home / ".qvantel" / "copilot" / "mcp.json"


def mcp_config_root_key(harness: Harness) -> str:
    """The top-level JSON key that holds MCP server entries.

    Claude (project ``.mcp.json`` and global ``~/.claude.json``) uses
    ``mcpServers``; VS Code Copilot uses ``servers``. Used by the merge
    code in ``commands/mcp.py``.
    """
    return "mcpServers" if harness == "claude" else "servers"
