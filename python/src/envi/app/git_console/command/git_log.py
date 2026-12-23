from envi.app.git_console.command.base import Command
from envi.app.git_console.command.utils import print_error, print_git_log
from envi.app.git_console.config import Config
from envi.app.git_console.context import Context

import re


class CommandGitLog(Command):
    def execute(self, arg_line: str | None, context: Context) -> bool:
        n = Config.DEFAULT_GIT_LOG_N
        if arg_line is not None:
            if match := re.search(r"^\s*(\d+)\s*$", arg_line):
                n = int(match.group(1))
            else:
                print_error("Invalid argument: An integer number of log lines expected")
                return False

        with self._log_shell_commands():
            print_git_log(n=n)
        return False
