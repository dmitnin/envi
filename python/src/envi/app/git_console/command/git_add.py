from envi.app.git_console.command.git_file import CommandGitFile
from envi.app.git_console.file import File
from envi.app.git_console.git import Git


class CommandGitAdd(CommandGitFile):
    def _do_execute(self, file: File) -> bool:
        with self._log_shell_commands():
            Git.add(file_path=Git.rel_path(file.path))
        return True
