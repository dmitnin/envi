from collections.abc import Callable
from typing import Self
import os


class FindResult:
    """
    The matching files and subdirectories of one directory, filled in by scan().
    """

    def __init__(self, dir_path: str):
        self._dir_path = dir_path
        self._file_names: list[str] | None = None
        self._subdir_results: list[FindResult] | None = None

    @property
    def dir_path(self) -> str:
        return self._dir_path

    @property
    def dir_name(self) -> str:
        return os.path.basename(self._dir_path)

    @property
    def file_names(self) -> list[str]:
        """
        Empty until scanned.
        """
        return self._file_names or []

    @property
    def subdir_results(self) -> list["FindResult"]:
        """
        Empty until scanned.
        """
        return self._subdir_results or []

    def is_scanned(self) -> bool:
        return self._file_names is not None and self._subdir_results is not None

    def is_empty(self) -> bool:
        """
        Scanned and found nothing. An unscanned directory may hold anything, so it isn't empty.
        """
        return self.is_scanned() and not self._file_names and not self._subdir_results

    def scan(self,
             filter_file: Callable[[str], bool],
             filter_dir: Callable[[str], bool],
             include_dots: bool) -> int:
        """
        List the directory once, keeping the files and subdirectories the filters accept.
        include_dots also offers "." and "..", if filter_dir accepts them.
        Return the number of entries read. An unreadable directory reads as empty.
        """
        if self.is_scanned():
            raise ValueError(f"Directory '{self._dir_path}' is already scanned")

        file_names: list[str] = []
        subdir_results: list[FindResult] = []
        self._file_names = file_names
        self._subdir_results = subdir_results

        def add_subdir_result(dir_name: str) -> None:
            subdir_results.append(FindResult(dir_path=os.path.join(self._dir_path, dir_name)))

        if include_dots:
            for dots in (".", ".."):
                if filter_dir(dots):
                    add_subdir_result(dir_name=dots)

        scanned_entries = 0

        try:
            with os.scandir(os.path.expanduser(self._dir_path)) as entries:
                for entry in entries:
                    scanned_entries += 1

                    if entry.is_file():
                        if filter_file(entry.name):
                            file_names.append(entry.name)
                    elif entry.is_dir():
                        if filter_dir(entry.name):
                            add_subdir_result(dir_name=entry.name)
        except OSError:
            pass

        return scanned_entries

    def remove_empty_subdirs(self) -> Self:
        """
        Drop the subdirectories, at any depth, that were scanned and hold no match.
        """
        if self._subdir_results is not None:
            self._subdir_results = [
                subdir_result
                    for subdir_result in self._subdir_results
                    if not subdir_result.remove_empty_subdirs().is_empty()
            ]

        return self
