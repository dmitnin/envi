from envi.app.fuzzy_find.command.base import Command
from envi.app.fuzzy_find.command.scan_arguments import ScanArguments
from envi.app.fuzzy_find.command.utils import ask_yes_no
from envi.app.fuzzy_find.error import FuzzyFindArgumentError
from envi.app.fuzzy_find.file_path.matched import MatchedFilePath
from envi.app.fuzzy_find.grep.file_grepper import FileGrepper
from envi.app.fuzzy_find.grep.options import GrepOptions
from envi.term.color import TermColor
from envi.term.colors import BOLD, GREEN, RED, RESET, REVERSE
from envi.term.status_line import StatusLine

import os
import shutil
from dataclasses import dataclass
from typing import override


@dataclass(frozen=True)
class LineChange:
    line_no: int
    old_line: str
    new_line: str
    match_count: int


class CommandReplace(Command):
    @property
    @override
    def name(self) -> str:
        return "replace"

    @classmethod
    @override
    def requires_text(cls) -> bool:
        return True

    @classmethod
    @override
    def usage(cls) -> list[str]:
        return ["[DIR] [PATTERN...] MATCH REPLACEMENT", "[DIR] [PATTERN...] -- MATCH REPLACEMENT"]

    @override
    def _parse_arguments(self, words: list[str], after_separator: list[str] | None) -> ScanArguments:
        """
        [DIR] [PATTERN...] -- MATCH REPLACEMENT, or [DIR] [PATTERN...] MATCH REPLACEMENT
        with DIR and PATTERNs in any order.
        """
        if after_separator is not None:
            if len(after_separator) != 2:
                raise FuzzyFindArgumentError(f"Command `{self.name}` requires a match and a replacement string")

            self._string_match, self._string_replace = after_separator
            return ScanArguments(words)

        else:
            if len(words) < 2:
                raise FuzzyFindArgumentError(f"Command `{self.name}` requires at least two arguments (match and replacement)")

            self._string_match, self._string_replace = words[-2:]
            return ScanArguments(words[:-2])

    @override
    def execute(self) -> None:
        matched_files = self._scan_and_match()
        if len(matched_files) == 0:
            return

        file_changes = self._find_changes(matched_files)
        if len(file_changes) == 0:
            print(f"No '{self._string_match}' found")
            return

        self._print_changes(file_changes)

        match_count = sum(change.match_count for changes in file_changes.values() for change in changes)
        matches = f"{match_count} match" + ("" if match_count == 1 else "es")
        files = f"{len(file_changes)} file" + ("" if len(file_changes) == 1 else "s")
        if not ask_yes_no(f"Replace {matches} in {files}?"):
            print("Nothing was changed")
            return

        for file_path in file_changes:
            self.file_replace(file_path, self._string_match, self._string_replace)

    def _find_changes(self, matched_files: list[MatchedFilePath]) -> dict[str, list[LineChange]]:
        """
        Returns the lines that would change, by file path, of the files that have any.
        """
        file_grepper = FileGrepper(
            patterns=[self._string_match],
            grep_options=GrepOptions(
                ignore_case=False,
                whole_words=False,
            ),
        )

        # Progress on the terminal only, never into a pipe.
        status_line = None if self.config.is_output_piped else StatusLine(message="", progress_total=len(matched_files))

        file_changes: dict[str, list[LineChange]] = {}
        for index, matched_file in enumerate(matched_files):
            file_path = self.scan_dir_prefix + matched_file.file_path

            if status_line is not None:
                status_line.update(message=f"{file_path}", progress_count=index + 1)

            if os.path.isdir(file_path):
                continue

            # grep first: it's quick, and it leaves out binary files.
            if len(file_grepper.execute(file_path=file_path, max_lines=1)) == 0:
                continue

            changes = self.file_changes(file_path, self._string_match, self._string_replace)
            if changes:
                file_changes[file_path] = changes

        if status_line is not None:
            status_line.finish()

        return file_changes

    def _print_changes(self, file_changes: dict[str, list[LineChange]]) -> None:
        for file_path, changes in file_changes.items():
            if self.config.colorize_output:
                print(f"{BOLD}{file_path}{RESET}")
            else:
                print(file_path)

            for change in changes:
                if self.config.colorize_output:
                    # The line in its color, the changing parts inverted. Between the matches: the line's
                    # text as it is in both, old and new.
                    parts = change.old_line.split(self._string_match)
                    def colored(color: TermColor, sign: str, changing: str) -> str:
                        inverted = f"{REVERSE}{changing}{RESET}{color}"
                        return f"{color}{change.line_no:6} {sign} {inverted.join(parts)}{RESET}"

                    print(colored(RED, "-", self._string_match))
                    print(colored(GREEN, "+", self._string_replace))
                else:
                    print(f"{change.line_no:6} - {change.old_line}")
                    print(f"{change.line_no:6} + {change.new_line}")

            print()

    @staticmethod
    def file_changes(file_path: str, pattern: str, replacement: str) -> list[LineChange] | None:
        """
        Returns the lines of a file that the replacement changes, or None if the file can't be read as UTF-8.
        """
        changes: list[LineChange] = []
        try:
            with open(file_path, "r", encoding="utf-8", newline="") as file:
                for line_no, line in enumerate(file, start=1):
                    if pattern in line:
                        changes.append(LineChange(
                            line_no=line_no,
                            old_line=line.rstrip("\r\n"),
                            new_line=line.replace(pattern, replacement).rstrip("\r\n"),
                            match_count=line.count(pattern),
                        ))
        except (OSError, UnicodeDecodeError) as e:
            print(f"File '{file_path}' is skipped: {e}")
            return None

        return changes

    @staticmethod
    def file_replace(input_file_path: str, pattern: str, replacement: str) -> None:
        temp_no = 1
        while os.path.exists(f"{input_file_path}.{temp_no}"):
            temp_no += 1

        output_file_path = f"{input_file_path}.{temp_no}"

        try:
            # newline="": line endings, e.g. "\r\n", stay as they are.
            with open(input_file_path, "r", encoding="utf-8", newline="") as input_file, \
                 open(output_file_path, "w", encoding="utf-8", newline="") as output_file:
                for input_line in input_file:
                    output_file.write(input_line.replace(pattern, replacement))

            # The new file gets the old one's permissions, e.g. stays executable.
            shutil.copymode(input_file_path, output_file_path)
            os.replace(output_file_path, input_file_path)
        except (OSError, UnicodeDecodeError) as e:
            print(f"File '{input_file_path}' was not changed: {e}")
            if os.path.exists(output_file_path):
                os.remove(output_file_path)
