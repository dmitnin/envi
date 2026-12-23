from envi.app.fuzzy_find.command.base import Command
from envi.app.fuzzy_find.command.utils import choose_option, run_vim
from envi.term.colors import BOLD, RED

import os
from typing import override


class CommandVim(Command):
    @property
    @override
    def name(self) -> str:
        return "vim"

    @property
    @override
    def with_subdirs(self) -> bool:
        return False

    @classmethod
    @override
    def requires_text(cls) -> bool:
        return True

    @override
    def execute(self) -> None:
        matched_files = self._scan_and_match()
        if len(matched_files) == 0:
            print("No matched files found")
            return

        MAX_RESULTS = 9
        count = min(len(matched_files), MAX_RESULTS)

        index = choose_option(
            options=[self.scan_dir_prefix + matched_files[i].colorized_file_path(color=BOLD + RED) for i in range(count)],
            total_count=len(matched_files),
            allow_all=True,
        )

        def file_path(index: int) -> str:
            return os.path.join(self.scan_dir_path, matched_files[index].file_path)

        if index is not None:
            if index >= 0:
                run_vim([file_path(index)])
            elif index == -1:
                run_vim(["-p", *(file_path(i) for i in range(count))])
