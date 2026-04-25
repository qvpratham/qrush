"""Smoke test: --version returns 0 and prints the right string."""

from __future__ import annotations

from typer.testing import CliRunner

from qrush import __version__
from qrush.app import app


def test_version_flag_exits_zero_and_prints_version() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert f"qrush {__version__}" in result.stdout


def test_version_constant_matches_pyproject() -> None:
    assert __version__ == "0.1.0"
