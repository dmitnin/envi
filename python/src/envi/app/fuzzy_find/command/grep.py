from envi.app.fuzzy_find.command.base import Command
from envi.app.fuzzy_find.command.utils import split_dir_and_pattern
from envi.app.fuzzy_find.error import FuzzyFindArgumentError
from envi.app.fuzzy_find.grep.file_grepper import FileGrepper
from envi.app.fuzzy_find.grep.options import GrepOptions
from envi.term.status_line import StatusLine

import os
from typing import override


class CommandGrep(Command):
    @property
    @override
    def name(self) -> str:
        return "grep"

    @classmethod
    @override
    def requires_text(cls) -> bool:
        return True

    @classmethod
    @override
    def usage(cls) -> str:
        return "GREP_PATTERN [DIR] [PATTERN], or [DIR] [PATTERN] -- GREP_PATTERN..."

    @override
    def _parse_arguments(self, words: list[str], after_separator: list[str] | None) -> None:
        """
        [DIR] [PATTERN] -- GREP_PATTERN..., or GREP_PATTERN [DIR] [PATTERN]
        with DIR and PATTERN in either order.
        """
        if after_separator is not None:
            if len(after_separator) == 0:
                raise FuzzyFindArgumentError(f"Command `{self.name}` requires at least one grep pattern")

            self._scan_dir_path, self._scan_pattern = split_dir_and_pattern(words, self.name)
            self._grep_patterns = after_separator

        else:
            if len(words) == 0:
                raise FuzzyFindArgumentError(f"Command `{self.name}` requires at least one argument")
            if len(words) > 3:
                raise FuzzyFindArgumentError(f"Too many arguments for command `{self.name}`: Use -- to specify multiple grep patterns")

            self._grep_patterns = [words[0]]
            self._scan_dir_path, self._scan_pattern = split_dir_and_pattern(words[1:], self.name)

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
            return

        file_grepper = self._build_file_grepper()

        # Progress on the terminal only, never into a pipe.
        status_line = None if self.config.is_output_piped else StatusLine(message="", progress_total=len(matched_files))

        for index, matched_file in enumerate(matched_files):
            file_path = self.scan_dir_prefix + matched_file.file_path

            if status_line is not None:
                status_line.update(message=f"{file_path}", progress_count=index + 1)

            if os.path.isdir(file_path):
                continue

            file_grepper.execute_and_print(file_path, colorize=self.config.colorize_output)

        if status_line is not None:
            status_line.finish()
