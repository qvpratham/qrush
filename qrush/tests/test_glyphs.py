"""Sanity checks for the VΛ rasteriser."""

from __future__ import annotations

from qrush.ui.glyphs import _build_va_grid, va_mark, wordmark


def test_va_grid_has_at_least_five_rows() -> None:
    rows = _build_va_grid()
    assert len(rows) >= 5, "sprint doc §7 requires the mark to be ≥5 lines tall"


def test_va_grid_contains_v_vertex_and_lambda_apex() -> None:
    rows = _build_va_grid()
    flat = "\n".join(rows)
    assert "V" in flat, "V vertex character should be stamped"
    assert "Λ" in flat, "Λ apex character should be stamped"


def test_va_grid_uses_box_drawing_diagonals() -> None:
    rows = _build_va_grid()
    flat = "\n".join(rows)
    # Both diagonals must appear — V and Λ each contribute one of each.
    assert "╲" in flat
    assert "╱" in flat


def test_va_mark_renderable_carries_qvantel_style() -> None:
    text = va_mark()
    assert "qvantel" not in str(text.style).lower()  # uses the hex, not a name
    # Style should reference the qvantel hex constant.
    from qrush.ui.theme import QVANTEL

    assert QVANTEL.lower() in str(text.style).lower()


def test_wordmark_returns_non_empty_renderable() -> None:
    text = wordmark()
    assert text.plain.strip()
    # Either pyfiglet ASCII art (multi-line block characters) or the
    # plain-text fallback ("QRUSH") — both should have ≥1 visible line.
    assert any(line.strip() for line in text.plain.splitlines())
