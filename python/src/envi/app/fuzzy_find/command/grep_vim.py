from envi.app.fuzzy_find.command.grep import CommandGrep
from envi.app.fuzzy_find.command.utils import choose_option, run_vim
from envi.app.fuzzy_find.file_path.matched import MatchedFilePath
from envi.app.fuzzy_find.grep.file_grepper import MatchedLine
from envi.term.colors import BOLD

import os
from typing import override


class CommandGrepVim(CommandGrep):
    @property
    @override
    def name(self) -> str:
        return "grepvim"

    @property
    @override
    def alias(self) -> str:
        return "grepvim"

    @override
    def execute(self) -> None:
        # TODO: Print grep_patterns and all other arguments if self.options.debug==True

        matched_files = self._scan_and_match()
        if len(matched_files) == 0:
            self._warn_nothing_found()
            return

        file_grepper = self._build_file_grepper()

        MAX_RESULTS = 9
        MAX_LINES = 3

        grepped_files: list[tuple[MatchedFilePath, list[MatchedLine]]] = []
        for matched_file in matched_files:
            path = self.scan_dir_prefix + matched_file.file_path
            if os.path.isdir(path):
                continue

            matched_lines = file_grepper.execute(path, max_lines=MAX_LINES)
            if len(matched_lines) == 0:
                continue

            grepped_files.append((matched_file, matched_lines))

        if len(grepped_files) == 0:
            self._warn_nothing_found()
            return

        count = min(len(grepped_files), MAX_RESULTS)

        def build_option(index: int) -> str:
            (matched_file, matched_lines) = grepped_files[index]
            result = self.scan_dir_prefix + matched_file.colorized_file_path(color=BOLD)

            assert len(matched_lines) <= MAX_LINES

            for matched_line in matched_lines:
                result += "\n" + "       " + file_grepper.colorized_line(line_no=matched_line.line_no, content=matched_line.content)

            return result + "\n"

        index = choose_option(
            options=[build_option(i) for i in range(count)],
            total_count=len(grepped_files),
        )

        def file_path(index: int) -> str:
            return os.path.join(self.scan_dir_path, grepped_files[index][0].file_path)

        def file_line(index: int) -> int | None:
            return grepped_files[index][1][0].line_no

        if index is not None:
            if index >= 0:
                run_vim([file_path(index), f"+{file_line(index)}"])
            elif index == -1:
                command = ["-p"]
                command.extend([file_path(0), f"+{file_line(0)}"])
                for i in range(1, count):
                    command.extend(["-c", f":tabnew {file_path(i)}", "-c", f":{file_line(i)}"])
                command.extend(["-c", "tabfirst"])

                run_vim(command)
