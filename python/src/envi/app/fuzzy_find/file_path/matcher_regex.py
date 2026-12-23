from envi.app.fuzzy_find.algorithm import Subsequence
from envi.app.fuzzy_find.file_path.matched import MatchedFilePath
from envi.app.fuzzy_find.file_path.matcher import FilePathMatcher

import re
from collections.abc import Callable
from typing import Any, override


class FilePathMatcherRegex(FilePathMatcher):
    """
    Matches the file name, the last path component, against a regex, e.g. of a glob or a file class.
    """

    def __init__(self, regex: re.Pattern[str]):
        self._regex = regex

    @override
    def try_match(self, file_path: str) -> MatchedFilePath | None:
        if len(file_path) == 0:
            raise ValueError("Empty file_path")

        # Try to match the rightmost path component only - only a file name
        begin_index = file_path.rfind("/") + 1

        if self._regex.search(file_path[begin_index:]):
            return MatchedFilePath(
                file_path=file_path,
                component_count=1,
                subsequence=Subsequence(indexes=list(range(begin_index, len(file_path)))),
            )
        else:
            return None

    @override
    def sorted_key(self) -> Callable[[MatchedFilePath], Any]:
        return lambda x: x.file_path
