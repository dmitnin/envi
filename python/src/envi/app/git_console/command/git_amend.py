from envi.app.git_console.command.base import Command
from envi.app.git_console.command.utils import check_git_message, normalize_git_message, print_error
from envi.app.git_console.context import Context
from envi.app.git_console.git import Git


class CommandGitAmend(Command):
    """
    Amend the last commit: with a message, replace its message; without, open the editor.
    """

    def execute(self, arg_line: str | None, context: Context) -> bool:
        if Git.is_commit_pushed("HEAD"):
            print_error("Cannot amend the last commit, because it's already been pushed to remote")
            return False

        message = None
        if arg_line is not None:
            message = normalize_git_message(arg_line)
            if not check_git_message(message):
                return False

        with self._log_shell_commands():
            Git.commit_amend(message=message)
        return True
