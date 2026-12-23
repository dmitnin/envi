import os
import re


def is_256_color_supported() -> bool:
    return "256color" in os.environ.get("TERM", "")


def is_true_color_supported() -> bool:
    colorterm = os.environ.get("COLORTERM", "").lower()
    return "truecolor" in colorterm or "24bit" in colorterm


def get_terminal_line_count() -> int:
    return os.get_terminal_size().lines


def get_terminal_column_count() -> int:
    return os.get_terminal_size().columns


def html_color_to_rgb(color: str) -> tuple[int, int, int]:
    """Parse '#RRGGBB' (the '#' is optional) into red, green and blue from 0 to 255."""
    if match := re.match(r"^#?([0-9A-Fa-f]{2})([0-9A-Fa-f]{2})([0-9A-Fa-f]{2})$", color):
        return (int(match.group(1), 16), int(match.group(2), 16), int(match.group(3), 16))
    else:
        raise ValueError(f"Invalid color format '{color}', expected '#RRGGBB'")
