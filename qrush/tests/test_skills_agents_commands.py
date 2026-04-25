"""End-to-end tests for the skills + agents list/open commands.

Verifies that interactive (slash) and Typer (subcommand) entry points
produce equivalent output against a tmp content root, satisfying the
sprint doc Task 8 'done when' criterion.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from qrush.app import app
from qrush.commands.agents import slash_handler as agents_slash
from qrush.commands.skills import slash_handler as skills_slash


def _seed_content(root: Path) -> None:
    """Two skills, two agents — enough to exercise list + open."""
    skills = root / "skills"
    agents = root / "agents"
    skills.mkdir(parents=True)
    agents.mkdir(parents=True)
    (skills / "code-review.md").write_text(
        "---\nname: code-review\ndescription: Qvantel code review conventions\n---\n"
        "# Code Review\n\nReview body.\n",
        encoding="utf-8",
    )
    (skills / "pr-description.md").write_text(
        "---\nname: pr-description\ndescription: PR description structure\n---\n"
        "# PR\n\nDetails.\n",
        encoding="utf-8",
    )
    (agents / "ticket-reviewer.md").write_text(
        "---\nname: ticket-reviewer\ndescription: Reviews Jira tickets\n---\n"
        "# Ticket\n\nFlow.\n",
        encoding="utf-8",
    )
    (agents / "standup.md").write_text(
        "---\nname: standup\ndescription: Daily standup summary\n---\n"
        "# Standup\n\nFlow.\n",
        encoding="utf-8",
    )


@pytest.fixture
def content_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    _seed_content(tmp_path)
    monkeypatch.setenv("QRUSH_CONTENT_ROOT", str(tmp_path))
    return tmp_path


# ─── skills ─────────────────────────────────────────────────────────


def test_skills_list_subcommand_prints_both_skills(
    content_root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["skills", "list"])
    assert result.exit_code == 0
    assert "code-review" in result.stdout
    assert "pr-description" in result.stdout


def test_skills_list_slash_prints_both_skills(
    content_root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    skills_slash(["list"])
    out = capsys.readouterr().out
    assert "code-review" in out
    assert "pr-description" in out


def test_skills_open_subcommand_renders_body(content_root: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["skills", "open", "code-review"])
    assert result.exit_code == 0
    assert "Review body" in result.stdout


def test_skills_open_slash_renders_body(
    content_root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    skills_slash(["open", "code-review"])
    assert "Review body" in capsys.readouterr().out


def test_skills_open_unknown_name_exits_nonzero(content_root: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["skills", "open", "missing"])
    assert result.exit_code != 0


def test_skills_slash_with_no_args_prints_usage(
    content_root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    skills_slash([])
    assert "usage" in capsys.readouterr().out.lower()


def test_skills_list_with_empty_content_dir(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("QRUSH_CONTENT_ROOT", str(tmp_path))
    skills_slash(["list"])
    out = capsys.readouterr().out
    assert "no skills" in out.lower()


# ─── agents ─────────────────────────────────────────────────────────


def test_agents_list_subcommand_prints_both_agents(content_root: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["agents", "list"])
    assert result.exit_code == 0
    assert "ticket-reviewer" in result.stdout
    assert "standup" in result.stdout


def test_agents_open_slash_renders_body(
    content_root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    agents_slash(["open", "standup"])
    assert "Standup" in capsys.readouterr().out
