"""Tests for the scope + harness picker."""

from __future__ import annotations

from io import StringIO

import pytest

from qrush.core.selector import SelectorError, from_flags, pick


def _io(input_text: str) -> tuple[StringIO, StringIO]:
    return StringIO(input_text), StringIO()


def test_pick_with_both_flags_skips_all_prompts() -> None:
    in_buf, out_buf = _io("")
    result = pick(scope="global", harness="copilot", in_stream=in_buf, out_stream=out_buf)
    assert result == ("global", "copilot")
    assert out_buf.getvalue() == ""


def test_pick_uses_defaults_when_user_hits_enter() -> None:
    in_buf, out_buf = _io("\n\n")
    assert pick(in_stream=in_buf, out_stream=out_buf) == ("project", "claude")


def test_pick_honours_explicit_numeric_choice() -> None:
    # 2 = global on first prompt, 2 = copilot on second.
    in_buf, out_buf = _io("2\n2\n")
    assert pick(in_stream=in_buf, out_stream=out_buf) == ("global", "copilot")


def test_pick_skips_only_supplied_flag() -> None:
    # scope passed by flag, harness still asked.
    in_buf, out_buf = _io("2\n")
    result = pick(scope="global", in_stream=in_buf, out_stream=out_buf)
    assert result == ("global", "copilot")


def test_pick_rejects_out_of_range_input() -> None:
    in_buf, out_buf = _io("9\n")
    with pytest.raises(SelectorError, match="out of range"):
        pick(in_stream=in_buf, out_stream=out_buf)


def test_pick_rejects_non_numeric_input() -> None:
    in_buf, out_buf = _io("yes\n")
    with pytest.raises(SelectorError, match="expected a number"):
        pick(in_stream=in_buf, out_stream=out_buf)


def test_from_flags_returns_none_for_unset() -> None:
    assert from_flags(None, None) == (None, None)


def test_from_flags_validates_scope() -> None:
    with pytest.raises(SelectorError, match="--scope"):
        from_flags("team", None)


def test_from_flags_validates_harness() -> None:
    with pytest.raises(SelectorError, match="--harness"):
        from_flags(None, "cursor")


def test_from_flags_passes_valid_values_through() -> None:
    assert from_flags("project", "claude") == ("project", "claude")
    assert from_flags("global", "copilot") == ("global", "copilot")
