from envi.app.git_console.command.base import Command
from envi.app.git_console.command.utils import print_error
from envi.app.git_console.context import Context
from envi.app.git_console.git import Git

import re


class CommandGitShow(Command):
    """
    Show a commit: the last one, the N-th last one (as numbered by `log`), or one by hash.
    """

    def execute(self, arg_line: str | None, context: Context) -> bool:
        if arg_line is None:
            n = 1
        elif match := re.search(r"^\s*-?(\d+)\s*$", arg_line):
            n = int(match.group(1))
            if n < 1:
                print_error(f"Invalid commit number {n}, expected 1 or more")
                return False
        elif match := re.search(r"^\s*([A-Fa-f0-9]{4,40})\s*$", arg_line):
            Git.show(commit_hash=match.group(1))
            return False
        else:
            print_error(f"Invalid argument '{arg_line}': Commit number or hash is expected")
            return False

        commit_hashes = Git.last_commit_hashes(max_n=n)
        if len(commit_hashes) < n:
            print_error(f"There are only {len(commit_hashes)} commits")
            return False

        Git.show(commit_hash=commit_hashes[-1])
        return False
