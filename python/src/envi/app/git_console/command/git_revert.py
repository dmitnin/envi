from envi.app.git_console.command.git_file_base import CommandGitFileBase
from envi.app.git_console.command.utils import print_error
from envi.app.git_console.file import File, Status
from envi.app.git_console.git import Git
from envi.shell import Shell

import os


class CommandGitRevert(CommandGitFileBase):
    """
    Discard a file's unstaged changes, or undo a staged rename.
    """

    def _do_execute(self, file: File) -> bool:
        path = Shell.quote(file.path)

        if file.status.is_unmerged:
            print_error(f"Cannot revert file {path} because it has a merge conflict, resolve it first")
            return False

        if file.status.is_unstaged:
            with self._log_shell_commands():
                Git.checkout(file_path=Git.rel_path(file.path))
            return True

        if file.status.is_untracked:
            print_error(f"Cannot revert file {path} because it is untracked")
            return False

        if file.status.staged != Status.RENAMED or file.old_path is None:
            print_error(f"Cannot revert file {path} because it is staged, reset it first")
            return False

        if os.path.exists(Git.abs_path(file.old_path)):
            print_error(f"Cannot revert file renaming to {path} because the original path "
                        f"{Shell.quote(file.old_path)} already exists")
            return False

        with self._log_shell_commands():
            Git.move(Git.rel_path(file.path), Git.rel_path(file.old_path))
        return True
