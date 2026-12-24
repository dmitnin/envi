from envi.app.fuzzy_find.grep.colorizer import GrepColorizerPalette, GrepColorizer
from envi.app.fuzzy_find.grep.options import GrepOptions
from envi.app.fuzzy_find.grep.pattern import GrepPattern
from envi.shell import Shell
from envi.term.colors import BOLD, MAGENTA

import subprocess


class MatchedLine:
    def __init__(self, line_no: int | None, content: str):
        self._line_no = line_no
        self._content = content

    @property
    def line_no(self) -> int | None:
        return self._line_no

    @property
    def content(self) -> str:
        return self._content


class FileGrepper:
    """
    Finds the lines of a file that match all patterns, by piping grep into grep.
    """

    def __init__(self, patterns: list[str], grep_options: GrepOptions):
        grep_patterns = [GrepPattern(pattern=p, grep_options=grep_options) for p in patterns]

        self._grep_args = [p.to_grep_args() for p in grep_patterns]
        self._regexes = [p.to_regex() for p in grep_patterns]

        palette = GrepColorizerPalette.standard_grep_palette()
        palette.color_matched2 = BOLD + MAGENTA if palette.color_matched else None
        self._colorizer = GrepColorizer(palette=palette)

    @property
    def colorizer(self) -> GrepColorizer:
        return self._colorizer

    def plain_line(self,
                   file_path: str | None = None,
                   line_no: int | None = None,
                   content: str | None = None) -> str:
        result = ""

        if file_path is not None:
            result += file_path + ":"

        if line_no is not None:
            result += str(line_no) + ":"

        if content is not None:
            result += content

        return result

    def colorized_line(self,
                       file_path: str | None = None,
                       line_no: int | None = None,
                       content: str | None = None) -> str:
        result = ""

        if file_path is not None:
            result += self.colorizer.colorize_file_path(file_path)
            result += self.colorizer.colorize_colon()

        if line_no is not None:
            result += self.colorizer.colorize_line_no(line_no)
            result += self.colorizer.colorize_colon()

        if content is not None:
            result += self.colorizer.colorize_content(content, self._regexes)

        return result

    def execute(self, file_path: str, max_lines: int | None = None) -> list[MatchedLine]:
        # Bytes that aren't UTF-8 become U+FFFD instead of failing the decoding.
        stdout = subprocess.run(
            self._build_command(file_path=file_path),
            shell=True, capture_output=True, text=True, errors="replace",
        ).stdout

        if stdout == "":
            return []

        result: list[MatchedLine] = []

        for line in stdout.splitlines():
            pair = line.split(":", maxsplit=1)

            result.append(
                MatchedLine(
                    line_no=(int(pair[0]) if len(pair) > 1 else None),
                    content=pair[-1],
                )
            )

            if max_lines is not None and len(result) >= max_lines:
                break

        return result

    def execute_and_print(self, file_path: str, colorize: bool) -> int:
        """
        Prints the matching lines of the file, and returns how many there were.
        """
        get_line = (self.colorized_line if colorize else self.plain_line)

        matched_lines = self.execute(file_path)
        for matched_line in matched_lines:
            print(get_line(
                file_path=file_path,
                line_no=matched_line.line_no,
                content=matched_line.content,
            ))
        return len(matched_lines)

    def _build_command(self, file_path: str) -> str:
        def grep(args: list[str]) -> str:
            return " ".join(Shell.arg(arg) for arg in ["grep", "--color=never", *args])

        # -I: a binary file that matches is skipped, not reported as "Binary file ... matches".
        result = grep(["-n", "-I", *self._grep_args[0], "--", file_path])

        for grep_args in self._grep_args[1:]:
            result += " | " + grep(grep_args)

        return result
