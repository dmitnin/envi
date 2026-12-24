from envi.app.fuzzy_find.command.scan_pattern.base import ScanPattern
from envi.app.fuzzy_find.file_path.matcher import FilePathMatcher
from envi.app.fuzzy_find.file_path.matcher_fuzzy import FilePathMatcherFuzzy

from typing import override


class ScanPatternFuzzy(ScanPattern):
    """
    A fuzzy pattern: "abc", "/abc" for file names only, "abc/" for directories only.
    """

    MATCH_COST = 1

    def __init__(self, word: str):
        self._file_name_only = word.startswith("/")
        self._directories_only = word.endswith("/")
        super().__init__(word.strip("/"))

    @property
    def file_name_only(self) -> bool:
        return self._file_name_only

    @property
    @override
    def directories_only(self) -> bool:
        return self._directories_only

    @override
    def build_matcher(self) -> FilePathMatcher:
        return FilePathMatcherFuzzy(
            pattern        = self.text,
            file_name_only = self.file_name_only,
            ignore_case    = self.ignore_case,
        )
