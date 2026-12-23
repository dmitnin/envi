from envi.app.git_console.command.git_file_base import CommandGitFileBase
from envi.app.git_console.file import File
from envi.app.git_console.git import Git


class CommandEdit(CommandGitFileBase):
    def _do_execute(self, file: File) -> bool:
        Git.edit(Git.rel_path(file.path))
        return False
