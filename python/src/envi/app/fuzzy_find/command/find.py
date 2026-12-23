from envi.app.fuzzy_find.command.base import Command
from envi.app.fuzzy_find.file_path.matched import MatchedFilePath
from envi.term.colors import BOLD, RED
import envi.debug as debug

import os
from typing import override


class CommandFind(Command):
    @property
    @override
    def name(self) -> str:
        return "find"

    @override
    def execute(self) -> None:
        matched_files = self._scan_and_match()

        max_results = self.options.max_results
        count = min(len(matched_files), max_results if max_results is not None else len(matched_files))

        def colorized(matched_file: MatchedFilePath) -> str:
            return matched_file.colorized_file_path(color=BOLD + RED)

        def plain(matched_file: MatchedFilePath) -> str:
            return matched_file.file_path

        get_file_path = (colorized if self.config.colorize_output else plain)

        for i in range(count):
            matched_file = matched_files[i]

            is_dir = os.path.isdir(self.scan_dir_prefix + matched_file.file_path)
            print(self.scan_dir_prefix + get_file_path(matched_file) + ("/" if is_dir else ""))

        if not self.config.is_output_piped:
            if count < len(matched_files):
                print(f"... {len(matched_files) - count} more ...")

        debug.log("")
        debug.log(self.chrono_stats.to_string())
