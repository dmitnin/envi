import re
from enum import Enum
from typing import overload


class TermColorLayer(Enum):
    BACKGROUND = "background"
    FOREGROUND = "foreground"


CODE_RESET = "\033[0m"
PATTERN_RESET = re.escape(CODE_RESET)


class TermColor:
    """A terminal escape sequence, e.g. a color or a text style."""

    def __init__(self, value: str):
        self._value = value

    @property
    def value(self) -> str:
        return self._value

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self._value!r})"

    def __str__(self) -> str:
        return self.value

    @overload
    def __add__(self, other: "TermColor | None") -> "TermColor": ...
    @overload
    def __add__(self, other: str) -> str: ...

    def __add__(self, other: "TermColor | str | None") -> "TermColor | str":
        """TermColor + TermColor is a TermColor, TermColor + str a str; None adds nothing."""
        if isinstance(other, TermColor):
            return TermColor(value=f"{self}{other}")
        elif isinstance(other, str):
            return f"{self}{other}"
        elif other is None:
            return self
        else:
            return NotImplemented

    @overload
    def __radd__(self, other: "TermColor | None") -> "TermColor": ...
    @overload
    def __radd__(self, other: str) -> str: ...

    def __radd__(self, other: "TermColor | str | None") -> "TermColor | str":
        if isinstance(other, TermColor):
            return TermColor(value=f"{other}{self}")
        elif isinstance(other, str):
            return f"{other}{self}"
        elif other is None:
            return self
        else:
            return NotImplemented

    def __call__(self, text: str) -> str:
        """Wrap text in this color, re-applying it after any reset inside the text."""
        reset_replace = f"{CODE_RESET}{self}"
        return str(self) + re.sub(PATTERN_RESET, reset_replace, text) + CODE_RESET
