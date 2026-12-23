from envi.app.git_console.command.git_file_base import CommandGitFileBase
from envi.app.git_console.command.utils import print_error
from envi.app.git_console.file import File, Status
from envi.app.git_console.git import Git


class CommandGitReset(CommandGitFileBase):
    """
    Unstage a file.
    """

    def _do_execute(self, file: File) -> bool:
        if file.status.staged == Status.RENAMED:
            print_error("Could not reset renamed file, revert it")
            return False

        with self._log_shell_commands():
            Git.reset(file_path=Git.rel_path(file.path))
        return True
