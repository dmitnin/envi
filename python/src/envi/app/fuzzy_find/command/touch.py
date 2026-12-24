from envi.app.fuzzy_find.command.base import Command
from envi.app.fuzzy_find.command.utils import choose_option, split_dir_and_pattern
from envi.app.fuzzy_find.error import FuzzyFindArgumentError

import os
import subprocess
from typing import override


class CommandTouch(Command):
    @property
    @override
    def name(self) -> str:
        return "touch"

    @property
    @override
    def file_name_required(self) -> bool:
        return False

    @override
    def execute(self) -> None:
        matched_files = self._scan_and_match()

        matched_dirs: list[str] = []
        def add_dir(dir_path: str) -> None:
            if dir_path not in matched_dirs:
                matched_dirs.append(dir_path)

        for matched_file in matched_files:
            file_path = self.scan_dir_prefix + matched_file.file_path
            if os.path.isdir(file_path):
                add_dir(file_path)
            elif os.path.isfile(file_path):
                add_dir(os.path.dirname(file_path))

        if len(matched_dirs) == 0:
            print("No matched files found")
            return

        MAX_RESULTS = 9
        count = min(len(matched_dirs), MAX_RESULTS)

        index = choose_option(
            options=[os.path.join(matched_dirs[i], self._touch_file_name) for i in range(count)],
            total_count=len(matched_dirs),
            allow_all=False,
        )

        if index is not None:
            touch_file_path = os.path.join(matched_dirs[index], self._touch_file_name)
            print(f"$ touch {touch_file_path}")
            subprocess.run(["touch", touch_file_path])

    @classmethod
    @override
    def usage(cls) -> str:
        return "[DIR] [PATTERN/]FILE_NAME, or DIR PATTERN FILE_NAME"

    @override
    def _parse_arguments(self, words: list[str], after_separator: list[str] | None) -> None:
        """
        [PATTERN/]FILE_NAME, DIR [PATTERN/]FILE_NAME, or DIR PATTERN FILE_NAME
        with DIR and PATTERN in either order.
        """
        words = words + (after_separator or [])

        match len(words):
            case 0:
                raise FuzzyFindArgumentError("Command `touch` requires at least one argument (new file name)")
            case 1:
                pattern_and_file = words[0]
            case 2:
                self._scan_dir_path = words[0]
                pattern_and_file = words[1]
            case 3:
                self._scan_dir_path, self._scan_pattern = split_dir_and_pattern(words[:2], self.name)
                self._touch_file_name = words[2]
                return
            case _:
                raise FuzzyFindArgumentError(f"Too many arguments for command `touch`: {words}")

        if "/" in pattern_and_file:
            self._scan_pattern, self._touch_file_name = pattern_and_file.rsplit("/", maxsplit=1)
        else:
            self._touch_file_name = pattern_and_file

        if self._touch_file_name == "":
            raise FuzzyFindArgumentError(f"No file name in '{pattern_and_file}'")
