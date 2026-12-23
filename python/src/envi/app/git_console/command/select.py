from envi.app.git_console.command.base import Command
from envi.app.git_console.command.utils import print_error
from envi.app.git_console.context import Context


class CommandSelect(Command):
    def execute(self, arg_line: str | None, context: Context) -> bool:
        if arg_line is None:
            print_error("File number argument is expected")
            return False
        try:
            file_index = self._parse_arg_file_no(arg_line=arg_line, context=context)
        except ValueError as e:
            print_error(str(e))
            return False

        context.set_last_file_path(file_path=context.files[file_index].path)
        return True
