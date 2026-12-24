from envi.app.git_console.colors import Colors
from envi.app.git_console.config import Config
from envi.app.git_console.context import Context
from envi.shell import Shell

import re
from abc import ABC, abstractmethod
from contextlib import AbstractContextManager


def print_shell_command(command: str) -> None:
    print(Colors.SHELL_COMMAND(f"$ {command}"))


class Command(ABC):

    @abstractmethod
    def execute(self, arg_line: str | None, context: Context) -> bool:
        """
        Run the command; return True if the file list should be refreshed and shown again.
        """

    def _parse_arg_file_no(self, arg_line: str, context: Context) -> int:
        """
        The index of the file given by its number in the list or its path. Raises ValueError.
        """
        arg_line = arg_line.strip()
        if match := re.search(r"^(\d+)$", arg_line):
            file_no = int(match.group(1))
            if file_no < 1 or file_no > len(context.files):
                raise ValueError(f"Invalid file number {file_no} (expected from range 1..{len(context.files)})")
            return file_no - 1

        file_index = context.find_file_index(file_path=arg_line)
        if file_index is None:
            raise ValueError(f"Argument '{arg_line}' is neither a file number nor a file path")
        return file_index

    def _log_shell_commands(self) -> AbstractContextManager[None]:
        """
        While active, print each git command before it runs, if Config.LOG_SHELL_COMMANDS.
        """
        return Shell.log_commands(log_func=print_shell_command if Config.LOG_SHELL_COMMANDS else None)
