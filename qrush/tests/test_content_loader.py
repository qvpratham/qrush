"""Tests for the skill + agent loaders."""

from __future__ import annotations

from pathlib import Path

import pytest

from qrush.core.content import (
    ContentError,
    find_agent,
    find_skill,
    load_agents,
    load_skills,
)


def _write(path: Path, frontmatter_block: str, body: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\n{frontmatter_block}\n---\n{body}", encoding="utf-8")


def test_empty_directories_return_empty_lists(tmp_path: Path) -> None:
    (tmp_path / "skills").mkdir()
    (tmp_path / "agents").mkdir()
    assert load_skills(tmp_path) == []
    assert load_agents(tmp_path) == []


def test_missing_directories_return_empty_lists(tmp_path: Path) -> None:
    # Sprint 1 ships an empty content/agents dir until Task 14; loaders
    # must not blow up if a sibling dir is also absent.
    assert load_skills(tmp_path) == []
    assert load_agents(tmp_path) == []


def test_well_formed_skill_loads(tmp_path: Path) -> None:
    _write(
        tmp_path / "skills" / "code-review.md",
        "name: code-review\ndescription: Qvantel code review conventions",
        "# Code Review\n\nBody goes here.\n",
    )
    skills = load_skills(tmp_path)
    assert len(skills) == 1
    skill = skills[0]
    assert skill.name == "code-review"
    assert skill.description == "Qvantel code review conventions"
    assert "Body goes here" in skill.body
    assert skill.path.name == "code-review.md"


def test_well_formed_agent_loads(tmp_path: Path) -> None:
    _write(
        tmp_path / "agents" / "ticket-reviewer.md",
        "name: ticket-reviewer\ndescription: Reviews Jira tickets",
        "Body.",
    )
    agents = load_agents(tmp_path)
    assert len(agents) == 1
    assert agents[0].name == "ticket-reviewer"


def test_skills_sorted_by_filename(tmp_path: Path) -> None:
    for slug in ("zebra", "apple", "mango"):
        _write(tmp_path / "skills" / f"{slug}.md", f"name: {slug}\ndescription: x")
    names = [s.name for s in load_skills(tmp_path)]
    assert names == ["apple", "mango", "zebra"]


def test_dotfiles_in_content_dirs_are_ignored(tmp_path: Path) -> None:
    (tmp_path / "skills").mkdir()
    (tmp_path / "skills" / ".gitkeep").write_text("")
    assert load_skills(tmp_path) == []


def test_missing_name_field_raises_content_error(tmp_path: Path) -> None:
    _write(tmp_path / "skills" / "broken.md", "description: no name here", "body")
    with pytest.raises(ContentError, match=r"broken\.md"):
        load_skills(tmp_path)


def test_missing_description_field_raises_content_error(tmp_path: Path) -> None:
    _write(tmp_path / "skills" / "broken.md", "name: broken", "body")
    with pytest.raises(ContentError, match=r"broken\.md"):
        load_skills(tmp_path)


def test_find_skill_returns_match_or_none(tmp_path: Path) -> None:
    _write(tmp_path / "skills" / "alpha.md", "name: alpha\ndescription: a")
    assert find_skill("alpha", tmp_path) is not None
    assert find_skill("missing", tmp_path) is None


def test_find_agent_returns_match_or_none(tmp_path: Path) -> None:
    _write(tmp_path / "agents" / "alpha.md", "name: alpha\ndescription: a")
    assert find_agent("alpha", tmp_path) is not None
    assert find_agent("missing", tmp_path) is None
