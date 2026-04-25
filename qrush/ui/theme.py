"""Design tokens from the 02g VΛ Mark variation.

Source: ``design-assets-cli/README.md`` § Design Tokens. Hex constants and
matching :class:`rich.style.Style` objects are exposed so callers can use
either form (Rich rendering uses styles; raw hex is needed for prompt_toolkit
and any direct ANSI work).
"""

from __future__ import annotations

from rich.style import Style

# ─── raw hex (for prompt_toolkit, ANSI fallbacks) ────────────────────
BG = "#0d0f12"
TEXT = "#dfe2e7"
QVANTEL = "#7AA8E5"  # VΛ mark + accent on dark bg
ACCENT = "#5B92FF"  # interactive: prompt ›, slash cmds, cursor
GREEN = "#84C896"  # ok / active
YELLOW = "#D9B36C"  # warn
RED = "#E37B7B"  # error
CYAN = "#6FC9D6"  # specialist agents

# Rich does not honour rgba() opacity in terminal output, so we approximate
# the design's translucent variants by darkening toward BG. The eyeball-test
# target is the design canvas; these values were picked to match the optical
# luminance of the rgba layers on the dark background.
DIM = "#7e848d"  # ~ rgba(223,226,231,0.55)
FAINT = "#4d5159"  # ~ rgba(223,226,231,0.28)
BORDER = "#1c1f24"  # ~ rgba(255,255,255,0.06) on BG

# ─── Rich styles ─────────────────────────────────────────────────────
S_TEXT = Style(color=TEXT)
S_DIM = Style(color=DIM)
S_FAINT = Style(color=FAINT)
S_QVANTEL = Style(color=QVANTEL, bold=True)
S_ACCENT = Style(color=ACCENT, bold=True)
S_GREEN = Style(color=GREEN)
S_YELLOW = Style(color=YELLOW)
S_RED = Style(color=RED)
S_CYAN = Style(color=CYAN)
S_BORDER = Style(color=BORDER)

# Font hint for pyfiglet wordmark rendering.
WORDMARK_FONT = "ansi_shadow"
WORDMARK_FONT_FALLBACK = "slant"
