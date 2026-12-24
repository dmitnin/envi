from envi.app.fuzzy_find.algorithm import find_shortest_subsequence
from envi.app.fuzzy_find.file_path.matched import MatchedFilePath
from envi.app.fuzzy_find.file_path.matcher import FilePathMatcher

from collections.abc import Callable
from typing import Any, override


class FilePathMatcherFuzzy(FilePathMatcher):
    """
    Matches the characters of a pattern in order, ignoring case unless told
    otherwise, in the file name and then in more and more of the path's last
    components.
    file_name_only tries the file name only. file_name_required rejects
    matches that end before the file name.
    """

    def __init__(self,
                 pattern: str,
                 file_name_only: bool = False,
                 file_name_required: bool = True,
                 ignore_case: bool = True):
        if len(pattern) == 0:
            raise ValueError("Empty pattern")

        self._pattern = pattern
        self._file_name_only = file_name_only
        self._file_name_required = file_name_required
        self._ignore_case = ignore_case

    @override
    def try_match(self, file_path: str) -> MatchedFilePath | None:
        if len(file_path) == 0:
            raise ValueError("Empty file_path")

        components = file_path.split('/')

        def get_prefix_length(count: int) -> int:
            # Add `count` for "/" characters
            return count + sum(len(components[i]) for i in range(count))

        components_to_try = (1 if self._file_name_only else len(components))
        current_path = ""

        for i in range(1, components_to_try + 1):
            # `i` - count of currently used path components (from the end of the `file_path`)
            if i > 1:
                current_path = components[-i] + "/" + current_path
            else:
                assert i == 1
                current_path = components[-i]

            if len(current_path) < len(self._pattern):
                continue

            # Find better matched indexes (more condensed).
            # For example, when searching for "py" instead of:
            #     ./lib/python/envi/arg_parser.py
            #                           ^       ^
            # to find:
            #     ./lib/python/envi/arg_parser.py
            #                                  ^^
            subsequence = find_shortest_subsequence(
                source=current_path,
                pattern=self._pattern,
                end_index=len(components[-i]),
                ignore_case=self._ignore_case,
            )

            if subsequence is not None:
                # Exit the loop if the last component (file name) didn't contribute to the match (only subdirs matched),
                # because file name in longer suffixes won't match either.
                if self._file_name_required and subsequence.last_index < len(current_path) - len(components[-1]):
                    break

                return MatchedFilePath(
                    file_path=file_path,
                    component_count=i,
                    subsequence=subsequence.shift(delta=get_prefix_length(len(components) - i)),
                )

        return None

    @override
    def sorted_key(self) -> Callable[[MatchedFilePath], Any]:
        return lambda x: x.distance()
