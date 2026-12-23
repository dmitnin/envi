from envi.args.completer.base import Completer
from envi.args.completer.find_result import FindResult

import fnmatch
import re
from collections import deque


class CompleterFile(Completer):
    """
    Completes a path to a file whose name matches a pattern.

    Offers the matching files and the subdirectories that hold one at any
    depth, so directories without a match aren't offered. Looking into
    subdirectories stops after max_scanned_entries directory entries; the ones
    not looked into yet are offered, since they may hold a match.
    """

    def __init__(self,
                 regex_pattern: str | re.Pattern[str] | None = None,
                 glob_pattern: str | None = None,
                 skip_dirs: set[str] | None = None,
                 max_scanned_entries: int | None = None):
        super().__init__(skip_dirs=skip_dirs)

        self._file_name_pattern = self._build_file_name_pattern(regex_pattern=regex_pattern, glob_pattern=glob_pattern)
        self._max_scanned_entries = max_scanned_entries

    @classmethod
    def _build_file_name_pattern(cls,
                                 regex_pattern: str | re.Pattern[str] | None,
                                 glob_pattern: str | None) -> re.Pattern[str] | None:
        if regex_pattern is not None:
            if glob_pattern is not None:
                raise ValueError("Set regex_pattern or glob_pattern, not both")
            return re.compile(regex_pattern)

        if glob_pattern is not None:
            return re.compile(fnmatch.translate(glob_pattern))

        return None

    def _file_name_matches(self, file_name: str) -> bool:
        return self._file_name_pattern is None or self._file_name_pattern.search(file_name) is not None

    def complete(self, arg: str) -> list[str]:
        dir_part, prefix = self._split(arg)
        return self._extract_suggestions(find_result=self._find_files(dir_part, prefix), prefix=dir_part)

    def _find_files(self, dir_part: str, prefix: str) -> FindResult:
        find_result, total_scanned_entries = self._scan_top(
            dir_part    = dir_part,
            prefix      = prefix,
            filter_file = self._file_name_matches,
            filter_dir  = self._dir_name_matches,
        )

        # "." and ".." are only offered, not looked into.
        to_scan = deque(r for r in find_result.subdir_results if r.dir_name not in (".", ".."))

        while to_scan and (self._max_scanned_entries is None or total_scanned_entries < self._max_scanned_entries):
            subdir_result = to_scan.popleft()

            total_scanned_entries += subdir_result.scan(
                filter_file  = lambda name: not name.startswith(".") and self._file_name_matches(name),
                filter_dir   = lambda name: not name.startswith(".") and self._dir_name_matches(name),
                include_dots = False,
            )

            to_scan += subdir_result.subdir_results

        return find_result.remove_empty_subdirs()

    def _extract_suggestions(self, find_result: FindResult, prefix: str) -> list[str]:
        subdir_results = find_result.subdir_results
        file_names = find_result.file_names

        # A lone subdirectory is opened right away, so one TAB goes as deep as it can.
        if not file_names and len(subdir_results) == 1 and subdir_results[0].dir_name not in (".", ".."):
            dir_result = subdir_results[0]
            if dir_result.is_scanned():
                return self._extract_suggestions(find_result=dir_result, prefix=f"{prefix}{dir_result.dir_name}/")

        return [
            f"{prefix}{name}"
                for name in sorted(r.dir_name for r in subdir_results) + sorted(file_names)
        ]
