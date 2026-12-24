from envi.app.fuzzy_find.algorithm import Subsequence
from envi.app.fuzzy_find.file_path.matched import MatchedFilePath
from envi.app.fuzzy_find.file_path.matcher import FilePathMatcher

import re
from typing import override


class FilePathMatcherRegex(FilePathMatcher):
    """
    Matches the file name, the last path component, against a regex, e.g. of a glob or a file class.
    The match highlights the part of the file name that the regex matched, and doesn't rank: no components, distance (0, 0).
    """

    def __init__(self, regex: re.Pattern[str]):
        self._regex = regex

    @override
    def try_match(self, file_path: str) -> MatchedFilePath | None:
        if len(file_path) == 0:
            raise ValueError("Empty file_path")

        # The rightmost path component only: the file name.
        begin_index = file_path.rfind("/") + 1
        match = self._regex.search(file_path[begin_index:])
        if match is None:
            return None

        return MatchedFilePath(
            file_path       = file_path,
            component_count = 0,
            subsequence     = Subsequence(indexes=list(range(begin_index + match.start(), begin_index + match.end()))),
            distance        = (0, 0),
        )
