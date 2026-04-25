"""Splash-renderer smoke tests."""

from __future__ import annotations

from io import StringIO
from pathlib import Path

import pytest
from rich.console import Console

from qrush.ui.splash import SplashState, gather_runtime_state, render_splash


def _render(state: SplashState, width: int = 100) -> str:
    buf = StringIO()
    console = Console(file=buf, width=width, force_terminal=False, legacy_windows=False)
    console.print(render_splash(state, width=width))
    return buf.getvalue()


def test_full_width_splash_contains_all_blocks() -> None:
    state = SplashState(
        skills_count=5,
        agents_count=3,
        mcp_total=2,
        mcp_active=2,
        mcp_active_names=("atlassian", "playwright"),
        cwd=Path.cwd(),
    )
    out = _render(state, width=100)

    assert "$ qrush" in out
    assert "Qvantel Agent Runtime" in out
    assert "model" in out and "azure" in out
    assert "skills" in out and "5" in out
    assert "agents" in out and "3" in out
    assert "mcp" in out and "atlassian" in out
    assert "/skills" in out and "/help" in out
    assert "Type a command" in out


def test_narrow_width_drops_va_mark_under_40_cols() -> None:
    state = gather_runtime_state()
    out = _render(state, width=39)
    # Diagonals should not appear when the mark is hidden.
    assert "╲" not in out
    assert "╱" not in out


def test_mid_width_drops_tagline_under_60_cols() -> None:
    state = gather_runtime_state()
    out = _render(state, width=55)
    # Letter-spaced tagline removed.
    assert "Q V A N T E L" not in out
    # But the kv-table is still rendered.
    assert "model" in out


def test_zero_active_mcp_uses_faint_registered_label() -> None:
    state = SplashState(skills_count=1, agents_count=1, mcp_total=3, mcp_active=0)
    out = _render(state, width=100)
    assert "registered" in out
    assert "active" not in out


def test_gather_runtime_state_reads_live_loader_counts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Adding a markdown file under content/skills/ must lift the count
    without code changes — sprint doc Task 6 'done when' criterion."""
    skills_dir = tmp_path / "skills"
    agents_dir = tmp_path / "agents"
    skills_dir.mkdir()
    agents_dir.mkdir()
    for slug in ("alpha", "beta", "gamma"):
        (skills_dir / f"{slug}.md").write_text(
            f"---\nname: {slug}\ndescription: x\n---\n", encoding="utf-8"
        )
    (agents_dir / "delta.md").write_text(
        "---\nname: delta\ndescription: x\n---\n", encoding="utf-8"
    )

    monkeypatch.setenv("QRUSH_CONTENT_ROOT", str(tmp_path))
    state = gather_runtime_state()
    assert state.skills_count == 3
    assert state.agents_count == 1
