"""Tests for the ``qrush setup`` shell-rc writer."""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from qrush.app import app
from qrush.commands.setup import detect_rc, write_setup


def test_write_setup_creates_rc_file_when_absent(tmp_path: Path) -> None:
    rc = tmp_path / ".bashrc"
    replaced = write_setup("ghcr.io/qvpratham/qrush:latest", rc, "posix")
    assert replaced is False
    body = rc.read_text(encoding="utf-8")
    assert "# >>> qrush >>>" in body
    assert "# <<< qrush <<<" in body
    assert "qrush()" in body
    assert "ghcr.io/qvpratham/qrush:latest" in body
    # Git Bash on Windows mangles the container target without this — see
    # _shell_block docstring. Must be present in every posix wrapper we emit.
    assert "MSYS_NO_PATHCONV=1" in body
    # Single home mount + matching env var: the global-claude MCP config
    # lives at ~/.claude.json (sibling of ~/.claude), unreachable from
    # narrowly-scoped mounts. See setup.py module docstring.
    assert '-v "$HOME":/host-home' in body
    assert "QRUSH_HOST_HOME=/host-home" in body


def test_write_setup_appends_to_existing_rc_without_clobbering(tmp_path: Path) -> None:
    rc = tmp_path / ".bashrc"
    rc.write_text("alias ll='ls -la'\nexport FOO=bar\n", encoding="utf-8")
    write_setup("img:1", rc, "posix")
    body = rc.read_text(encoding="utf-8")
    assert "alias ll" in body
    assert "export FOO=bar" in body
    assert "qrush()" in body


def test_write_setup_replaces_existing_block_in_place(tmp_path: Path) -> None:
    rc = tmp_path / ".bashrc"
    rc.write_text("alias x='y'\n", encoding="utf-8")
    write_setup("img:1", rc, "posix")
    replaced = write_setup("img:2", rc, "posix")
    assert replaced is True
    body = rc.read_text(encoding="utf-8")
    # Only one block (no duplication), with the new image.
    assert body.count("# >>> qrush >>>") == 1
    assert "img:1" not in body
    assert "img:2" in body
    assert "alias x='y'" in body


def test_fish_flavour_emits_function_and_argv(tmp_path: Path) -> None:
    rc = tmp_path / "config.fish"
    write_setup("img:1", rc, "fish")
    body = rc.read_text(encoding="utf-8")
    assert "function qrush" in body
    assert "$argv" in body
    assert "qrush()" not in body


def test_detect_rc_picks_zshrc_for_zsh() -> None:
    rc, flavour = detect_rc("/usr/bin/zsh")
    assert rc.name == ".zshrc"
    assert flavour == "posix"


def test_detect_rc_picks_fish_config_for_fish() -> None:
    rc, flavour = detect_rc("/usr/local/bin/fish")
    assert rc.name == "config.fish"
    assert flavour == "fish"


def test_detect_rc_falls_back_to_bashrc_when_shell_unset() -> None:
    rc, flavour = detect_rc(None)
    assert rc.name == ".bashrc"
    assert flavour == "posix"


def test_setup_typer_command_writes_to_explicit_rc(tmp_path: Path) -> None:
    runner = CliRunner()
    rc = tmp_path / ".bashrc"
    result = runner.invoke(app, ["setup", "--rc", str(rc), "--image", "ghcr.io/test:abc"])
    assert result.exit_code == 0
    assert "ghcr.io/test:abc" in rc.read_text(encoding="utf-8")
