"""qrush — Qvantel runtime CLI."""

from __future__ import annotations

import contextlib
import sys

__version__ = "0.1.0"


def _ensure_utf8_stdio() -> None:
    """Reconfigure stdio to UTF-8 so box-drawing glyphs render everywhere.

    When Python launches under a non-UTF-8 console codepage (Windows
    cp1252 inside Git Bash, for example), writing ``╲`` or ``Λ`` raises
    UnicodeEncodeError. ``reconfigure`` is a no-op on streams already in
    UTF-8, so this is safe to call at import time.
    """
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            with contextlib.suppress(OSError, ValueError):
                reconfigure(encoding="utf-8")


_ensure_utf8_stdio()
