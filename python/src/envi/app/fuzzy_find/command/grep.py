from envi.app.fuzzy_find.command.base import Command
from envi.app.fuzzy_find.command.scan_arguments import ScanArguments
from envi.app.fuzzy_find.error import FuzzyFindArgumentError
from envi.app.fuzzy_find.grep.file_grepper import FileGrepper
from envi.app.fuzzy_find.grep.options import GrepOptions
from envi.shell import Shell
from envi.term.status_line import StatusLine

import os
import sys
from typing import override


class CommandGrep(Command):
    @property
    @override
    def name(self) -> str:
        return "grep"

    @property
    def alias(self) -> str:
        """The command's alias in static/bashrc.sh, for messages."""
        return "grepf"

    @classmethod
    @override
    def requires_text(cls) -> bool:
        return True

    @classmethod
    @override
    def usage(cls) -> list[str]:
        return ["GREP_PATTERN [DIR] [PATTERN...]", "[DIR] [PATTERN...] -- GREP_PATTERN..."]

    @override
    def _parse_arguments(self, words: list[str], after_separator: list[str] | None) -> ScanArguments:
        """
        [DIR] [PATTERN...] -- GREP_PATTERN..., or GREP_PATTERN [DIR] [PATTERN...]
        with DIR and PATTERNs in any order.
        """
        # Without "--", the grep pattern is taken by position, the first word: then the words are
        # kept for the warning about a wrong order
        self._positional_words = words if after_separator is None else None

        if after_separator is not None:
            if len(after_separator) == 0:
                raise FuzzyFindArgumentError(f"Command `{self.name}` requires at least one grep pattern")

            self._grep_patterns = after_separator
            return ScanArguments(words)

        else:
            if len(words) == 0:
                raise FuzzyFindArgumentError(f"Command `{self.name}` requires at least one argument")

            self._grep_patterns = [words[0]]
            return ScanArguments(words[1:])

    def _warn_nothing_found(self) -> None:
        """
        Called when nothing is found. Without "--", the first word is the grep pattern: when it's a
        directory, the words were likely given in the wrong order, e.g. `grepf lib/ Word`. Then the
        first later word that isn't a directory is suggested as the grep pattern, before DIR.
        """
        words = self._positional_words
        if words is None or not os.path.isdir(words[0]):
            return

        dir_path, rest = words[0], words[1:]
        grep_pattern = next((word for word in rest if not os.path.isdir(word)), None)
        if grep_pattern is None:
            return

        rest.remove(grep_pattern)

        suggestion = " ".join(Shell.arg(word) for word in [self.alias, grep_pattern, dir_path, *rest])
        print(f"Nothing found, did you mean `{suggestion}`?", file=sys.stderr)

    def _build_file_grepper(self) -> FileGrepper:
        return FileGrepper(
            patterns=self._grep_patterns,
            grep_options=GrepOptions(
                ignore_case=self.options.ignore_case,
                whole_words=self.options.words,
            ),
        )

    @override
    def execute(self) -> None:
        # TODO: Print grep_patterns and all other arguments if self.options.debug==True

        matched_files = self._scan_and_match()
        if len(matched_files) == 0:
            self._warn_nothing_found()
            return

        file_grepper = self._build_file_grepper()

        # Progress on the terminal only, never into a pipe.
        status_line = None if self.config.is_output_piped else StatusLine(message="", progress_total=len(matched_files))

        matched_line_count = 0
        for index, matched_file in enumerate(matched_files):
            file_path = self.scan_dir_prefix + matched_file.file_path

            if status_line is not None:
                status_line.update(message=f"{file_path}", progress_count=index + 1)

            if os.path.isdir(file_path):
                continue

            matched_line_count += file_grepper.execute_and_print(file_path, colorize=self.config.colorize_output)

        if status_line is not None:
            status_line.finish()

        if matched_line_count == 0:
            self._warn_nothing_found()
