from envi.app.git_console.colors import Colors
from envi.app.git_console.command.base import Command
from envi.app.git_console.command.git_diff import diff_args
from envi.app.git_console.command.utils import print_error
from envi.app.git_console.context import Context
from envi.app.git_console.file import File
from envi.app.git_console.git import Git
from envi.term.colors import RESET
from envi.term.utils import readline_prompt

import os


HELP = "a - add, s - skip, d - show the diff again, e - edit, q - quit"


class CommandInteractive(Command):
    """
    Go through the files with unstaged changes: show each diff, then add or skip.
    """

    def __init__(self, with_untracked: bool = False):
        self._with_untracked = with_untracked

    def execute(self, arg_line: str | None, context: Context) -> bool:
        files = [
            file for file in context.files
            if file.status.is_unstaged or (self._with_untracked and file.status.is_untracked)
        ]

        added = False
        for file in files:
            # Deleted files have nothing to show or edit.
            if not os.path.isfile(Git.abs_path(file.path)):
                continue

            self._print_full_diff(file=file)

            while True:
                try:
                    user_input = input(readline_prompt(f"{Colors.INTERACTIVE_PROMPT}{file.path}> ")).strip().lower()
                except (EOFError, KeyboardInterrupt):
                    print(RESET)
                    return added
                print(RESET)

                match user_input:
                    case "q":
                        return added
                    case "s":
                        break
                    case "a":
                        with self._log_shell_commands():
                            Git.add(file_path=Git.rel_path(file.path))
                        print()
                        added = True
                        break
                    case "d":
                        self._print_full_diff(file=file)
                    case "e":
                        Git.edit(Git.rel_path(file.path))
                    case _:
                        print_error(f"Unknown command '{user_input}': {HELP}")
                        print()

        return added

    def _print_full_diff(self, file: File) -> None:
        Git.diff(Git.rel_path(file.path), pager="less", **diff_args(file, staged=False))
        print()
