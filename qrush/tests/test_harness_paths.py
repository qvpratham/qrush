"""Tests for the harness path resolver — every cell in sprint doc §9."""

from __future__ import annotations

from pathlib import Path

import pytest

from qrush.core.harness import (
    VALID_HARNESSES,
    VALID_KINDS,
    VALID_SCOPES,
    mcp_config_root_key,
    resolve_path,
)


@pytest.fixture
def cwd(tmp_path: Path) -> Path:
    return tmp_path / "workspace"


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    monkeypatch.setenv("QRUSH_HOST_HOME", str(fake_home))
    return fake_home


# ─── skills ─────────────────────────────────────────────────────────


def test_skill_project_claude(cwd: Path, home: Path) -> None:
    assert resolve_path("skill", "code-review", "project", "claude", cwd=cwd) == (
        cwd / ".claude" / "skills" / "code-review" / "SKILL.md"
    )


def test_skill_project_copilot(cwd: Path, home: Path) -> None:
    assert resolve_path("skill", "code-review", "project", "copilot", cwd=cwd) == (
        cwd / ".github" / "instructions" / "code-review.instructions.md"
    )


def test_skill_global_claude(cwd: Path, home: Path) -> None:
    assert resolve_path("skill", "code-review", "global", "claude", cwd=cwd) == (
        home / ".claude" / "skills" / "code-review" / "SKILL.md"
    )


def test_skill_global_copilot_writes_under_qvantel_dir(cwd: Path, home: Path) -> None:
    assert resolve_path("skill", "code-review", "global", "copilot", cwd=cwd) == (
        home / ".qvantel" / "copilot" / "instructions" / "code-review.instructions.md"
    )


# ─── agents ─────────────────────────────────────────────────────────


def test_agent_project_claude(cwd: Path, home: Path) -> None:
    assert resolve_path("agent", "ticket-reviewer", "project", "claude", cwd=cwd) == (
        cwd / ".claude" / "agents" / "ticket-reviewer.md"
    )


def test_agent_project_copilot(cwd: Path, home: Path) -> None:
    assert resolve_path("agent", "ticket-reviewer", "project", "copilot", cwd=cwd) == (
        cwd / ".github" / "instructions" / "agent-ticket-reviewer.instructions.md"
    )


def test_agent_global_claude(cwd: Path, home: Path) -> None:
    assert resolve_path("agent", "ticket-reviewer", "global", "claude", cwd=cwd) == (
        home / ".claude" / "agents" / "ticket-reviewer.md"
    )


def test_agent_global_copilot_writes_under_qvantel_dir(cwd: Path, home: Path) -> None:
    assert resolve_path("agent", "ticket-reviewer", "global", "copilot", cwd=cwd) == (
        home / ".qvantel" / "copilot" / "instructions" / "agent-ticket-reviewer.instructions.md"
    )


# ─── mcp configs ────────────────────────────────────────────────────


def test_mcp_project_claude(cwd: Path, home: Path) -> None:
    assert resolve_path("mcp", "filesystem", "project", "claude", cwd=cwd) == cwd / ".mcp.json"


def test_mcp_project_copilot(cwd: Path, home: Path) -> None:
    assert resolve_path("mcp", "filesystem", "project", "copilot", cwd=cwd) == (
        cwd / ".vscode" / "mcp.json"
    )


def test_mcp_global_claude(cwd: Path, home: Path) -> None:
    assert resolve_path("mcp", "filesystem", "global", "claude", cwd=cwd) == home / ".claude.json"


def test_mcp_global_copilot_writes_under_qvantel_dir(cwd: Path, home: Path) -> None:
    assert resolve_path("mcp", "filesystem", "global", "copilot", cwd=cwd) == (
        home / ".qvantel" / "copilot" / "mcp.json"
    )


# ─── helpers + validation ───────────────────────────────────────────


def test_mcp_root_key_for_each_harness() -> None:
    assert mcp_config_root_key("claude") == "mcpServers"
    assert mcp_config_root_key("copilot") == "servers"


def test_resolve_rejects_unknown_kind(cwd: Path, home: Path) -> None:
    with pytest.raises(ValueError, match="unknown kind"):
        resolve_path("hatchet", "x", "project", "claude", cwd=cwd)  # type: ignore[arg-type]


def test_resolve_rejects_unknown_scope(cwd: Path, home: Path) -> None:
    with pytest.raises(ValueError, match="unknown scope"):
        resolve_path("skill", "x", "team", "claude", cwd=cwd)  # type: ignore[arg-type]


def test_resolve_rejects_unknown_harness(cwd: Path, home: Path) -> None:
    with pytest.raises(ValueError, match="unknown harness"):
        resolve_path("skill", "x", "project", "cursor", cwd=cwd)  # type: ignore[arg-type]


def test_valid_constants_match_documented_options() -> None:
    assert VALID_SCOPES == ("project", "global")
    assert VALID_HARNESSES == ("claude", "copilot")
    assert VALID_KINDS == ("skill", "agent", "mcp")


def test_qrush_host_home_unset_falls_back_to_real_home(
    cwd: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("QRUSH_HOST_HOME", raising=False)
    path = resolve_path("skill", "code-review", "global", "claude", cwd=cwd)
    assert path == Path.home() / ".claude" / "skills" / "code-review" / "SKILL.md"
