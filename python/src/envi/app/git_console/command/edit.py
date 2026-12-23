from envi.app.git_console.command.git_file import CommandGitFile
from envi.app.git_console.file import File
from envi.app.git_console.git import Git


class CommandEdit(CommandGitFile):
    def _do_execute(self, file: File) -> bool:
        Git.edit(Git.rel_path(file.path))
        return False
