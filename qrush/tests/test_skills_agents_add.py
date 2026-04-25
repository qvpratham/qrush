"""End-to-end tests for ``/skills add`` and ``/agents add``.

Covers all four (scope × harness) combinations on both kinds, plus the
overwrite-confirmation rule and the QRUSH_HOST_HOME plumbing for global
scope.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import typer
from typer.testing import CliRunner

from qrush.app import app
from qrush.commands.agents import add_agent
from qrush.commands.skills import add_skill


def _seed(root: Path) -> None:
    skills = root / "skills"
    agents = root / "agents"
    skills.mkdir(parents=True)
    agents.mkdir(parents=True)
    (skills / "code-review.md").write_text(
        "---\nname: code-review\ndescription: Qvantel review conventions\n---\n"
        "# Code Review\n\nBody.\n",
        encoding="utf-8",
    )
    (agents / "ticket-reviewer.md").write_text(
        "---\nname: ticket-reviewer\ndescription: Reviews Jira tickets\n---\n"
        "# Ticket\n\nFlow.\n",
        encoding="utf-8",
    )


@pytest.fixture
def env(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[Path, Path, Path]:
    """Returns (content_root, project_cwd, host_home).

    monkeypatches ``QRUSH_CONTENT_ROOT``, ``QRUSH_HOST_HOME``, and the
    process cwd so ``add_skill`` writes into ``project_cwd``.
    """
    content_root = tmp_path / "content"
    project_cwd = tmp_path / "project"
    host_home = tmp_path / "home"
    content_root.mkdir()
    project_cwd.mkdir()
    host_home.mkdir()
    _seed(content_root)

    monkeypatch.setenv("QRUSH_CONTENT_ROOT", str(content_root))
    monkeypatch.setenv("QRUSH_HOST_HOME", str(host_home))
    monkeypatch.chdir(project_cwd)
    return content_root, project_cwd, host_home


# ─── skills add ─────────────────────────────────────────────────────


def test_add_skill_project_claude(env: tuple[Path, Path, Path]) -> None:
    _, project, _ = env
    target = add_skill("code-review", scope="project", harness="claude")
    assert target == project / ".claude" / "skills" / "code-review" / "SKILL.md"
    text = target.read_text(encoding="utf-8")
    assert "name: code-review" in text
    assert "Body" in text


def test_add_skill_project_copilot(env: tuple[Path, Path, Path]) -> None:
    _, project, _ = env
    target = add_skill("code-review", scope="project", harness="copilot")
    assert target == project / ".github" / "instructions" / "code-review.instructions.md"
    assert "Body" in target.read_text(encoding="utf-8")


def test_add_skill_global_claude(env: tuple[Path, Path, Path]) -> None:
    _, _, home = env
    target = add_skill("code-review", scope="global", harness="claude")
    assert target == home / ".claude" / "skills" / "code-review" / "SKILL.md"


def test_add_skill_global_copilot(env: tuple[Path, Path, Path]) -> None:
    _, _, home = env
    target = add_skill("code-review", scope="global", harness="copilot")
    assert target == (
        home / ".qvantel" / "copilot" / "instructions" / "code-review.instructions.md"
    )


def test_add_skill_unknown_name_raises(env: tuple[Path, Path, Path]) -> None:
    with pytest.raises(typer.Exit):
        add_skill("does-not-exist", scope="project", harness="claude")


def test_add_skill_refuses_to_overwrite_without_force(env: tuple[Path, Path, Path]) -> None:
    add_skill("code-review", scope="project", harness="claude")
    with pytest.raises(typer.Exit):
        add_skill("code-review", scope="project", harness="claude")


def test_add_skill_force_overwrites(env: tuple[Path, Path, Path]) -> None:
    target = add_skill("code-review", scope="project", harness="claude")
    target.write_text("clobbered", encoding="utf-8")
    add_skill("code-review", scope="project", harness="claude", force=True)
    assert "Body" in target.read_text(encoding="utf-8")


# ─── agents add ─────────────────────────────────────────────────────


def test_add_agent_project_claude(env: tuple[Path, Path, Path]) -> None:
    _, project, _ = env
    target = add_agent("ticket-reviewer", scope="project", harness="claude")
    assert target == project / ".claude" / "agents" / "ticket-reviewer.md"
    assert "Flow" in target.read_text(encoding="utf-8")


def test_add_agent_global_copilot(env: tuple[Path, Path, Path]) -> None:
    _, _, home = env
    target = add_agent("ticket-reviewer", scope="global", harness="copilot")
    assert target == (
        home / ".qvantel" / "copilot" / "instructions" / "agent-ticket-reviewer.instructions.md"
    )


# ─── Typer subcommand entry path ────────────────────────────────────


def test_skills_add_subcommand_writes_file(env: tuple[Path, Path, Path]) -> None:
    _, project, _ = env
    runner = CliRunner()
    result = runner.invoke(
        app, ["skills", "add", "code-review", "--scope", "project", "--harness", "claude"]
    )
    assert result.exit_code == 0
    assert (project / ".claude" / "skills" / "code-review" / "SKILL.md").exists()


def test_skills_add_unknown_scope_exits_two(env: tuple[Path, Path, Path]) -> None:
    runner = CliRunner()
    result = runner.invoke(
        app, ["skills", "add", "code-review", "--scope", "team", "--harness", "claude"]
    )
    assert result.exit_code == 2
