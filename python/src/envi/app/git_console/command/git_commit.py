from envi.app.git_console.command.base import Command
from envi.app.git_console.command.utils import check_git_message, normalize_git_message, print_error, print_git_log
from envi.app.git_console.config import Config
from envi.app.git_console.context import Context
from envi.app.git_console.file import Section
from envi.app.git_console.git import Git


class CommandGitCommit(Command):
    def execute(self, arg_line: str | None, context: Context) -> bool:
        if arg_line is None:
            print_error("Empty commit message")
            return False

        message = normalize_git_message(arg_line)
        if not check_git_message(message):
            return False

        if not context.has_files_in(Section.STAGED):
            print_error("No staged files to commit")
            return False

        with self._log_shell_commands():
            Git.commit(message=message)

        if Config.GIT_LOG_N_AFTER_COMMIT > 0:
            print()
            print_git_log(n=Config.GIT_LOG_N_AFTER_COMMIT)

        # The committed files left the list: refresh it, so file numbers match again.
        return True
