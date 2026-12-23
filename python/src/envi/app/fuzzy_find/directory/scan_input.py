from envi.app.fuzzy_find.globs import glob_to_regex, looks_like_glob
from envi.utils.list import any_of

import re


class DirectoryScanInput:
    """
    What to scan: a directory, and the names or globs of subdirectories not to go into.
    """

    def __init__(self, dir_path: str, skip_subdirs: list[str]):
        self._dir_path: str = dir_path
        self._skip_subdirs: list[str] = skip_subdirs

        self._skip_subdir_set: set[str] = set()
        self._skip_subdir_regexes: list[re.Pattern[str]] = []

        for subdir in self._skip_subdirs:
            if looks_like_glob(subdir):
                self._skip_subdir_regexes.append(glob_to_regex(subdir, whole_string=True))
            else:
                self._skip_subdir_set.add(subdir)

    @property
    def dir_path(self) -> str:
        return self._dir_path

    @property
    def skip_subdirs(self) -> list[str]:
        return self._skip_subdirs

    def is_subdir_to_skip(self, subdir: str) -> bool:
        return (subdir in self._skip_subdir_set) or \
               any_of(self._skip_subdir_regexes, lambda regex: regex.search(subdir) is not None)
