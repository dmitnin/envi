from envi.app.fuzzy_find.directory.scan_result import DirectoryScanResult

import re


class DirectoryScanFilter:
    """
    Picks the paths of a scan: files and/or subdirectories whose names pass --exclude and --include.
    """

    def __init__(self,
                 with_files: bool = True,
                 with_subdirs: bool = True,
                 exclude_regexes: list[re.Pattern[str]] | None = None,
                 include_regexes: list[re.Pattern[str]] | None = None):
        self._with_files = with_files
        self._with_subdirs = with_subdirs
        self._exclude_regexes = exclude_regexes or []
        self._include_regexes = include_regexes or []

    @property
    def with_files(self) -> bool:
        return self._with_files

    @property
    def with_subdirs(self) -> bool:
        return self._with_subdirs

    def apply(self, scan_result: DirectoryScanResult) -> list[str]:
        file_paths: list[str] = []

        if self.with_files:
            for entry in scan_result.files:
                if self.is_good(entry.name):
                    file_paths.append(entry.full_name)

        if self.with_subdirs:
            for entry in scan_result.subdirs:
                if self.is_good(entry.name):
                    file_paths.append(entry.full_name)

        return sorted(file_paths)

    def is_good(self, file_name: str) -> bool:
        for exclude_regex in self._exclude_regexes:
            if exclude_regex.search(file_name):
                return False

        if len(self._include_regexes) == 0:
            return True

        for include_regex in self._include_regexes:
            if include_regex.search(file_name):
                return True

        return False
