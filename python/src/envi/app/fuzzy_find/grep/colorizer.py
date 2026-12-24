from envi.app.fuzzy_find.algorithm import split_by_regex_matches
from envi.shell import Shell
from envi.term.color import TermColor
from envi.term.colors import RESET

import re
from dataclasses import dataclass


@dataclass
class GrepColorizerPalette:
    color_file_path: TermColor | str | None = None
    color_colon:     TermColor | str | None = None
    color_line_no:   TermColor | str | None = None
    color_matched:   TermColor | str | None = None
    color_matched2:  TermColor | str | None = None  # Where two or more patterns match

    @classmethod
    def standard_grep_palette(cls) -> "GrepColorizerPalette":
        """
        The colors grep itself uses, e.g. set by GREP_COLORS, found by running grep once.
        """
        result = GrepColorizerPalette()

        stdout = Shell.execute("echo ABC | grep --color=always B -n -H | cat -v", capture_output=True)

        if not stdout:
            return result

        lines = stdout.splitlines()
        line = re.sub(r"\^\[\[K", "", lines[0])
        tokens = re.split(r"(\^\[\[(?:\d+(?:;\d+)?)?m)", line)

        current_color = None
        def get_current_color() -> str | None:
            return f"\033[{current_color}m" if current_color is not None else None

        for token in tokens:
            if token == "":
                continue
            elif token == "(standard input)":
                result.color_file_path = get_current_color()
            elif token == ":":
                result.color_colon = get_current_color()
            elif token == "1":
                result.color_line_no = get_current_color()
            elif token == "B":
                result.color_matched = get_current_color()
            elif match := re.match(r"^\^\[\[(\d+(?:;\d+)?)?m$", token):
                current_color = match.group(1)

        return result


class GrepColorizer:
    def __init__(self, palette: GrepColorizerPalette):
        self._palette = palette

    @property
    def palette(self) -> GrepColorizerPalette:
        return self._palette

    def colorize_file_path(self, file_path: str) -> str:
        return self._colorized(file_path, self.palette.color_file_path)

    def colorize_line_no(self, line_no: int) -> str:
        return self._colorized(str(line_no), self.palette.color_line_no)

    def colorize_colon(self) -> str:
        return self._colorized(":", self.palette.color_colon)

    def colorize_content(self, content: str, regexes: list[re.Pattern[str]]) -> str:
        result = ""
        for subcontent, match_count in split_by_regex_matches(content, regexes):
            if match_count == 0:
                result += subcontent
            elif match_count == 1:
                result += self._colorized(subcontent, self.palette.color_matched)
            else:
                result += self._colorized(subcontent, self.palette.color_matched2 or self.palette.color_matched)

        return result

    def _colorized(self, value: str, color: TermColor | str | None) -> str:
        if color is None:
            return value
        else:
            return color + value + RESET
