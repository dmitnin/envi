from envi.app.git_console.command.git_file_base import CommandGitFileBase
from envi.app.git_console.file import File
from envi.app.git_console.git import Git
from envi.term.utils import get_terminal_line_count


def diff_args(file: File, staged: bool) -> dict[str, bool]:
    """
    Ignore whitespace changes, unless they're the only changes.
    """
    args = {
        "staged": staged,
        "ignore_all_space": True,
        "minimal": True,
        "new_file": file.status.is_untracked,
    }
    if Git.diff_line_count(Git.rel_path(file.path), **args) == 0:
        args["ignore_all_space"] = False
    return args


class CommandGitDiff(CommandGitFileBase):
    def __init__(self, staged: bool):
        self._staged = staged

    def _do_execute(self, file: File) -> bool:
        # A file with only staged changes shows them even with `d`.
        staged = self._staged or (file.status.is_staged and not file.status.is_unstaged)
        args = diff_args(file, staged=staged)

        # A diff that fits on the screen is printed, a longer one goes to less.
        if Git.diff_line_count(Git.rel_path(file.path), **args) < get_terminal_line_count():
            Git.diff(Git.rel_path(file.path), pager="none", **args)
        else:
            Git.diff(Git.rel_path(file.path), pager="less", **args)

        return False
