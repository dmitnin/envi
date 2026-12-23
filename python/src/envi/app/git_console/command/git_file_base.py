from envi.app.git_console.command.base import Command
from envi.app.git_console.command.utils import print_error
from envi.app.git_console.context import Context
from envi.app.git_console.file import File

from abc import abstractmethod


class CommandGitFileBase(Command):
    """
    A command on one file: the one given by number or path, else the one selected last.
    """

    def execute(self, arg_line: str | None, context: Context) -> bool:
        if arg_line is not None:
            try:
                file_index = self._parse_arg_file_no(arg_line=arg_line, context=context)
            except ValueError as e:
                print_error(str(e))
                return False
        else:
            file_index = context.last_file_index
            if file_index is None:
                print_error("File number argument is expected")
                return False

        file = context.files[file_index]
        context.set_last_file_path(file_path=file.path)

        return self._do_execute(file=file)

    @abstractmethod
    def _do_execute(self, file: File) -> bool:
        ...
