"""Dispatch + handler-registry tests.

The interactive prompt loop itself is hard to unit-test (it owns stdin),
so we verify the parts that can be tested in isolation: parsing, the
handler registry, and the built-in /help, /exit, and unknown-command
behaviours.
"""

from __future__ import annotations

import pytest

from qrush.ui.repl import (
    CommandResult,
    dispatch,
    get_handler,
    register,
    registered_commands,
)


def test_blank_line_is_a_noop() -> None:
    assert dispatch("") == CommandResult(exit_repl=False)
    assert dispatch("   ") == CommandResult(exit_repl=False)


def test_free_form_input_is_ignored_in_sprint_one(
    capsys: pytest.CaptureFixture[str],
) -> None:
    result = dispatch("how do I write a PR description?")
    assert result == CommandResult(exit_repl=False)
    captured = capsys.readouterr()
    assert "free-form input ignored" in captured.out.lower() or "/help" in captured.out


def test_exit_command_signals_repl_exit() -> None:
    assert dispatch("/exit").exit_repl is True
    assert dispatch("/quit").exit_repl is True


def test_unknown_command_keeps_repl_alive(capsys: pytest.CaptureFixture[str]) -> None:
    result = dispatch("/nonsense")
    assert result.exit_repl is False
    captured = capsys.readouterr()
    assert "unknown command" in captured.out.lower()


def test_help_command_prints_reference(capsys: pytest.CaptureFixture[str]) -> None:
    dispatch("/help")
    out = capsys.readouterr().out.lower()
    assert "/skills" in out
    assert "/agents" in out
    assert "/mcp" in out
    assert "/help" in out


def test_register_overrides_existing_handler() -> None:
    seen: list[list[str]] = []

    def custom(args: list[str]) -> CommandResult:
        seen.append(args)
        return CommandResult()

    original = get_handler("skills")
    assert original is not None
    try:
        register("skills", custom)
        dispatch("/skills list")
        dispatch("/skills add code-review --scope project")
    finally:
        register("skills", original)

    assert seen == [["list"], ["add", "code-review", "--scope", "project"]]


def test_registered_commands_include_built_ins() -> None:
    cmds = registered_commands()
    for expected in ("help", "exit", "quit", "skills", "agents", "mcp"):
        assert expected in cmds


def test_args_split_on_whitespace() -> None:
    seen: list[list[str]] = []

    def custom(args: list[str]) -> CommandResult:
        seen.append(args)
        return CommandResult()

    original = get_handler("skills")
    assert original is not None
    try:
        register("skills", custom)
        dispatch("/skills   open    code-review")
    finally:
        register("skills", original)

    assert seen == [["open", "code-review"]]
