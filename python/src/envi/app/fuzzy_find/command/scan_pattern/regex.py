from envi.app.fuzzy_find.command.scan_pattern.base import ScanPattern
from envi.app.fuzzy_find.file_path.matcher import FilePathMatcher
from envi.app.fuzzy_find.file_path.matcher_regex import FilePathMatcherRegex
from envi.app.fuzzy_find.utils import pattern_to_regex

from typing import override


class ScanPatternRegex(ScanPattern):
    """
    A glob or a file class, matched to file names. It narrows the paths and highlights what it matched, but doesn't rank them.
    """

    def __init__(self, word: str):
        super().__init__(word)
        self._regex = pattern_to_regex(word, ignore_case=self.ignore_case)

    @override
    def build_matcher(self) -> FilePathMatcher:
        return FilePathMatcherRegex(regex=self._regex)
