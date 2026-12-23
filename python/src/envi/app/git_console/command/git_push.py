from envi.app.git_console.command.base import Command
from envi.app.git_console.command.utils import print_git_log
from envi.app.git_console.config import Config
from envi.app.git_console.context import Context
from envi.app.git_console.git import Git


class CommandGitPush(Command):
    def execute(self, arg_line: str | None, context: Context) -> bool:
        print(f"Pushing to origin {Git.current_branch()}...")
        print(flush=True)

        with self._log_shell_commands():
            Git.push()

        if Config.GIT_LOG_N_AFTER_PUSH > 0:
            print()
            print_git_log(n=Config.GIT_LOG_N_AFTER_PUSH)
        return False
