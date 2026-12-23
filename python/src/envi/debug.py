"""
A debug log for a tool's --debug option: log() prints to stderr in italics
once set_enabled(True) is called, and does nothing otherwise.
"""

from envi.term.colors import ITALIC, RESET

import sys


_enabled = False


def set_enabled(enabled: bool) -> None:
    global _enabled
    _enabled = enabled


def is_enabled() -> bool:
    return _enabled


def log(line: str = "") -> None:
    if _enabled:
        print(f"{ITALIC}{line}{RESET}", file=sys.stderr)
