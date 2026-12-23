from envi.app.git_console.config import Config
from envi.app.git_console.file import File, Section
from envi.app.git_console.git_status import git_status
from envi.utils.list import find_first_index


class Context:
    """The file list shown to the user, and the file selected last."""

    def __init__(self):
        self._files: list[File] = []
        self._last_file_path: str | None = None

    def update(self) -> None:
        files = git_status(expand_untracked_dirs=Config.EXPAND_UNTRACKED_DIRS)
        self._files = sorted(files, key=lambda f: (f.section, f.path))

    @property
    def files(self) -> list[File]:
        return self._files

    def is_empty(self) -> bool:
        return len(self._files) == 0

    def files_filtered_by(self, section: Section) -> list[File]:
        return [file for file in self._files if file.section == section]

    def has_files_in(self, section: Section) -> bool:
        return any(file.section == section for file in self._files)

    @property
    def last_file_path(self) -> str | None:
        return self._last_file_path

    def set_last_file_path(self, file_path: str) -> None:
        self._last_file_path = file_path

    def reset_last_file_path(self) -> None:
        self._last_file_path = None

    @property
    def last_file_index(self) -> int | None:
        if self._last_file_path is None:
            return None
        return self.find_file_index(self._last_file_path)

    def find_file_index(self, file_path: str) -> int | None:
        return find_first_index(self._files, lambda file: file.path == file_path)
