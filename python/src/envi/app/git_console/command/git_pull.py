from envi.app.git_console.command.base import Command
from envi.app.git_console.context import Context
from envi.app.git_console.git import Git


class CommandGitPull(Command):
    def execute(self, arg_line: str | None, context: Context) -> bool:
        print(f"Pulling from origin {Git.current_branch()}...")
        print(flush=True)

        with self._log_shell_commands():
            Git.pull()
        return True
