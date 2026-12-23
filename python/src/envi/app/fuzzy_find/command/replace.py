from envi.app.fuzzy_find.command.base import Command
from envi.app.fuzzy_find.command.utils import split_dir_and_pattern
from envi.app.fuzzy_find.error import FuzzyFindError
from envi.app.fuzzy_find.grep.file_grepper import FileGrepper
from envi.app.fuzzy_find.grep.options import GrepOptions
from envi.term.status_line import StatusLine

import os
import shutil
from typing import override


class CommandReplace(Command):
    @property
    @override
    def name(self) -> str:
        return "replace"

    @property
    @override
    def with_subdirs(self) -> bool:
        return False

    @classmethod
    @override
    def requires_text(cls) -> bool:
        return True

    @override
    def _parse_arguments(self, words: list[str], after_separator: list[str] | None) -> None:
        """
        [DIR] [PATTERN] -- MATCH REPLACEMENT, or [DIR] [PATTERN] MATCH REPLACEMENT
        with DIR and PATTERN in either order.
        """
        if after_separator is not None:
            if len(after_separator) != 2:
                raise FuzzyFindError(f"Command `{self.name}` requires a match and a replacement string")

            self._scan_dir_path, self._scan_pattern = split_dir_and_pattern(words, self.name)
            self._string_match, self._string_replace = after_separator

        else:
            if len(words) < 2:
                raise FuzzyFindError(f"Command `{self.name}` requires at least two arguments (match and replacement)")
            if len(words) > 4:
                raise FuzzyFindError(f"Too many arguments for command `{self.name}`")

            self._string_match, self._string_replace = words[-2:]
            self._scan_dir_path, self._scan_pattern = split_dir_and_pattern(words[:-2], self.name)

    @override
    def execute(self) -> None:
        matched_files = self._scan_and_match()
        if len(matched_files) == 0:
            return

        file_grepper = FileGrepper(
            patterns=[self._string_match],
            grep_options=GrepOptions(
                ignore_case=False,
                whole_words=False,
            ),
        )

        # Progress on the terminal only, never into a pipe.
        status_line = None if self.config.is_output_piped else StatusLine(message="", progress_total=len(matched_files))

        for index, matched_file in enumerate(matched_files):
            file_path = self.scan_dir_prefix + matched_file.file_path

            if status_line is not None:
                status_line.update(message=f"{file_path}", progress_count=index + 1)

            if os.path.isdir(file_path):
                continue

            matched_lines = file_grepper.execute(file_path=file_path, max_lines=1)
            if len(matched_lines) > 0:
                self.file_replace(
                    input_file_path=file_path,
                    pattern=self._string_match,
                    replacement=self._string_replace,
                )

        if status_line is not None:
            status_line.finish()

    def file_replace(self, input_file_path: str, pattern: str, replacement: str) -> None:
        temp_no = 1
        while os.path.exists(f"{input_file_path}.{temp_no}"):
            temp_no += 1

        output_file_path = f"{input_file_path}.{temp_no}"

        try:
            # newline="": line endings, e.g. "\r\n", stay as they are.
            with open(input_file_path, "r", encoding="utf-8", newline="") as input_file, \
                 open(output_file_path, "w", encoding="utf-8", newline="") as output_file:
                line_no = 0
                for input_line in input_file:
                    line_no += 1
                    output_line = input_line.replace(pattern, replacement)
                    output_file.write(output_line)
                    if output_line != input_line:
                        print(f"{input_file_path}:{line_no}:{output_line}", end="" if output_line.endswith("\n") else "\n")

            # The new file gets the old one's permissions, e.g. stays executable.
            shutil.copymode(input_file_path, output_file_path)
            os.replace(output_file_path, input_file_path)
        except (OSError, UnicodeDecodeError) as e:
            print(f"File '{input_file_path}' was not changed: {e}")
            if os.path.exists(output_file_path):
                os.remove(output_file_path)
