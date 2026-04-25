"""VΛ mark + ``qrush`` wordmark renderers.

The VΛ mark is rasterised from the same SVG polylines used in the design
bundle (``cli/banner-logos.jsx`` → ``MBanner_VAMark``):

* V: ``(10,12) → (30,58) → (50,12)``
* Λ: ``(60,58) → (80,12) → (100,58)``

These coordinates live in a 110×70 viewBox. We rasterise them onto a
character grid (5 rows × 14 cols by default) using box-drawing diagonals
``╲`` ``╱``, which keeps the rounded-cap silhouette legible in
monospaced terminals.

The wordmark uses pyfiglet's ``ansi_shadow`` font, falling back to
``slant`` and finally to plain bold text if pyfiglet is unavailable.

Run ``python -m qrush.ui.glyphs`` to preview both side by side.
"""

from __future__ import annotations

from itertools import pairwise

from rich.columns import Columns
from rich.console import Console
from rich.padding import Padding
from rich.style import Style
from rich.text import Text

from qrush.ui.theme import (
    QVANTEL,
    S_TEXT,
    WORDMARK_FONT,
    WORDMARK_FONT_FALLBACK,
)

# ─── VΛ mark ────────────────────────────────────────────────────────

# Geometry from the design SVG, in (x, y) pairs (110 × 70 viewBox).
_V_POINTS: tuple[tuple[int, int], ...] = ((10, 12), (30, 58), (50, 12))
_LAMBDA_POINTS: tuple[tuple[int, int], ...] = ((60, 58), (80, 12), (100, 58))

# Character grid for the rasterised mark. We use a wide grid (20 cols × 5
# rows) because terminal cells are ~2:1 (h:w) — squeezing horizontally
# would crush the diagonals into vertical bars. 5 rows is the design
# minimum specified in sprint doc §7.
_GRID_W = 20
_GRID_H = 5

# Design stroke extent inside the SVG viewBox: x ∈ [10, 100], y ∈ [12, 58].
# Mapping the *stroke bounds* (not the full 110×70 viewBox) onto the grid
# uses every row + column the design actually paints into.
_VB_X0, _VB_X1 = 10, 100
_VB_Y0, _VB_Y1 = 12, 58


def _rasterise_polyline(
    grid: list[list[str]],
    points: tuple[tuple[int, int], ...],
) -> None:
    """Draw a polyline onto ``grid`` using box-drawing diagonals.

    For each segment, walks one row at a time and computes the
    intersecting column. This guarantees exactly one character per row
    per segment — no horizontal doubling from over-sampling.

    Character pick: ``╲`` for descending segments (y grows with x) and
    ``╱`` for ascending (y shrinks with x). At the apex/vertex where two
    segments meet, the second segment writes its own char into the
    shared cell, which keeps the silhouette clean.
    """
    vb_h = _VB_Y1 - _VB_Y0
    vb_w = _VB_X1 - _VB_X0

    for (x0_vb, y0_vb), (x1_vb, y1_vb) in pairwise(points):
        char = "╲" if (x1_vb - x0_vb) * (y1_vb - y0_vb) > 0 else "╱"

        # Iterate over each grid row touched by this segment.
        row_lo = round((min(y0_vb, y1_vb) - _VB_Y0) * (_GRID_H - 1) / vb_h)
        row_hi = round((max(y0_vb, y1_vb) - _VB_Y0) * (_GRID_H - 1) / vb_h)

        dy = y1_vb - y0_vb
        dx = x1_vb - x0_vb

        for row in range(row_lo, row_hi + 1):
            yv = _VB_Y0 + row * vb_h / (_GRID_H - 1)
            t = (yv - y0_vb) / dy if dy else 0.0
            t = max(0.0, min(1.0, t))
            xv = x0_vb + dx * t
            col = round((xv - _VB_X0) * (_GRID_W - 1) / vb_w)
            if 0 <= col < _GRID_W and 0 <= row < _GRID_H:
                grid[row][col] = char


def _stamp_vertex(grid: list[list[str]], point: tuple[int, int], char: str) -> None:
    """Overwrite the cell at ``point`` (in viewBox coords) with ``char``.

    Used so the V vertex and Λ apex render as the literal letterforms,
    matching the design's rounded-cap intent (otherwise the second
    segment to render at that cell wins, producing visual asymmetry).
    """
    vb_w = _VB_X1 - _VB_X0
    vb_h = _VB_Y1 - _VB_Y0
    x_vb, y_vb = point
    col = round((x_vb - _VB_X0) * (_GRID_W - 1) / vb_w)
    row = round((y_vb - _VB_Y0) * (_GRID_H - 1) / vb_h)
    if 0 <= col < _GRID_W and 0 <= row < _GRID_H:
        grid[row][col] = char


def _build_va_grid() -> list[str]:
    grid = [[" "] * _GRID_W for _ in range(_GRID_H)]
    _rasterise_polyline(grid, _V_POINTS)
    _rasterise_polyline(grid, _LAMBDA_POINTS)
    _stamp_vertex(grid, _V_POINTS[1], "V")
    _stamp_vertex(grid, _LAMBDA_POINTS[1], "Λ")
    return ["".join(row).rstrip() for row in grid]


def va_mark() -> Text:
    """Return the VΛ mark as a Rich :class:`Text`, in qvantel blue."""
    rows = _build_va_grid()
    text = Text("\n".join(rows), style=f"bold {QVANTEL}")
    return text


# ─── qrush wordmark ─────────────────────────────────────────────────


def _figlet(text: str, font: str) -> str | None:
    try:
        from pyfiglet import Figlet
    except ImportError:
        return None
    try:
        return Figlet(font=font, width=200).renderText(text).rstrip("\n")
    except Exception:
        return None


def wordmark(label: str = "qrush") -> Text:
    """Render the ``qrush`` wordmark.

    Tries ``ansi_shadow`` first (the design's preferred face), then
    ``slant``, then falls back to a plain bold rendering.
    """
    rendered = _figlet(label, WORDMARK_FONT) or _figlet(label, WORDMARK_FONT_FALLBACK)
    if rendered is None:
        return Text(label.upper(), style=S_TEXT + Style.parse("bold"))
    # Strip trailing whitespace from each line so the right edge is clean.
    cleaned = "\n".join(line.rstrip() for line in rendered.splitlines())
    return Text(cleaned, style=S_TEXT + Style.parse("bold"))


# ─── preview entrypoint ─────────────────────────────────────────────


def main() -> None:
    """``python -m qrush.ui.glyphs`` — preview mark + wordmark side-by-side."""
    console = Console(legacy_windows=False)
    console.print()
    console.print(
        Columns(
            [Padding(va_mark(), (0, 2, 0, 0)), wordmark()],
            expand=False,
            equal=False,
        )
    )
    console.print()


if __name__ == "__main__":
    main()
