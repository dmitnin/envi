from envi.app.git_console.command.base import Command
from envi.app.git_console.context import Context


class CommandSkip(Command):
    """
    Unselect the selected file.
    """

    def execute(self, arg_line: str | None, context: Context) -> bool:
        context.reset_last_file_path()
        return True
