from enum import Enum


class Alignment(Enum):
    LEFT   = 0
    CENTER = 1
    RIGHT  = 2


def spaces(n: int) -> str:
    return " " * n


def align_string(s: str, length: int, alignment: Alignment) -> str:
    """
    Pad s with spaces to length; s must not be longer.
    """
    assert len(s) <= length, f"Cannot align string of length {len(s)} in {length} characters"

    padding = length - len(s)
    if padding <= 0:
        return s

    match alignment:
        case Alignment.LEFT:
            return s + spaces(padding)
        case Alignment.RIGHT:
            return spaces(padding) + s
        case Alignment.CENTER:
            padding_left = int(padding / 2 + 0.51)
            padding_right = padding - padding_left
            return spaces(padding_left) + s + spaces(padding_right)
        case _:  # pragma: no cover
            raise ValueError(f"Unknown alignment {alignment}")
