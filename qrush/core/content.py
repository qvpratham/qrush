"""Skill + agent loaders.

Reads markdown files from ``$QRUSH_CONTENT_ROOT/skills/`` and
``$QRUSH_CONTENT_ROOT/agents/``. ``QRUSH_CONTENT_ROOT`` is set to
``/app/content`` inside the Docker image; locally we fall back to the
repo's ``content/`` directory so ``uv run`` works without the container.

Each markdown file is expected to have YAML frontmatter with at least a
``name`` and ``description`` key. Files lacking either raise a clear
:class:`ContentError` naming the offending path — silent skipping was
considered and rejected because a malformed file in the image would
otherwise show up only as a missing splash count.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import frontmatter

ContentKind = Literal["skill", "agent"]


class ContentError(Exception):
    """Raised when a markdown file under ``content/`` is malformed."""


@dataclass(frozen=True, slots=True)
class Skill:
    name: str
    description: str
    body: str
    path: Path


@dataclass(frozen=True, slots=True)
class Agent:
    name: str
    description: str
    body: str
    path: Path


def content_root() -> Path:
    """Resolve the on-disk root for skills/agents/registry.

    Order of preference:

    1. ``QRUSH_CONTENT_ROOT`` env var (set by the Dockerfile).
    2. ``<repo>/content`` — lets ``uv run qrush`` work without the image.
    """
    override = os.environ.get("QRUSH_CONTENT_ROOT")
    if override:
        return Path(override)
    # Walk up from this file: qrush/core/content.py → qrush/ → repo root.
    return Path(__file__).resolve().parent.parent.parent / "content"


def _parse_markdown(path: Path) -> tuple[str, str, str]:
    """Return ``(name, description, body)`` for a frontmatter markdown file.

    Raises :class:`ContentError` with the offending path if the file is
    missing required keys or unparseable.
    """
    try:
        post = frontmatter.load(str(path))
    except Exception as exc:  # frontmatter raises plain Exception on bad YAML
        raise ContentError(f"failed to parse frontmatter in {path}: {exc}") from exc

    name = post.metadata.get("name")
    description = post.metadata.get("description")
    if not isinstance(name, str) or not name.strip():
        raise ContentError(f"{path}: missing or empty 'name' frontmatter field")
    if not isinstance(description, str) or not description.strip():
        raise ContentError(f"{path}: missing or empty 'description' frontmatter field")
    return name.strip(), description.strip(), post.content


def _load_dir(kind: ContentKind, root: Path | None = None) -> list[tuple[str, str, str, Path]]:
    """Walk a content subdirectory and return parsed entries sorted by name.

    Skills live in ``<root>/skills/<name>.md``; agents in
    ``<root>/agents/<name>.md``. Files starting with ``.`` (e.g. .gitkeep)
    are ignored.
    """
    base = (root or content_root()) / f"{kind}s"
    if not base.exists():
        return []

    entries: list[tuple[str, str, str, Path]] = []
    for path in sorted(base.glob("*.md")):
        if path.name.startswith("."):
            continue
        name, description, body = _parse_markdown(path)
        entries.append((name, description, body, path))
    return entries


def load_skills(root: Path | None = None) -> list[Skill]:
    return [Skill(name, desc, body, path) for name, desc, body, path in _load_dir("skill", root)]


def load_agents(root: Path | None = None) -> list[Agent]:
    return [Agent(name, desc, body, path) for name, desc, body, path in _load_dir("agent", root)]


def find_skill(name: str, root: Path | None = None) -> Skill | None:
    for skill in load_skills(root):
        if skill.name == name:
            return skill
    return None


def find_agent(name: str, root: Path | None = None) -> Agent | None:
    for agent in load_agents(root):
        if agent.name == name:
            return agent
    return None
