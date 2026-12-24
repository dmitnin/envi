from envi.app.fuzzy_find.algorithm import Subsequence
from envi.app.fuzzy_find.command.scan_arguments import ScanArguments
from envi.app.fuzzy_find.config import Config
from envi.app.fuzzy_find.directory.scan_filter import DirectoryScanFilter
from envi.app.fuzzy_find.directory.scan_input import DirectoryScanInput
from envi.app.fuzzy_find.directory.scan_progress import DirectoryScanProgress
from envi.app.fuzzy_find.directory.scan_result import DirectoryScanResult
from envi.app.fuzzy_find.directory.scanner import DirectoryScanner
from envi.app.fuzzy_find.error import FuzzyFindError
from envi.app.fuzzy_find.file_path.matched import MatchedFilePath
from envi.app.fuzzy_find.git_file.scanner import GitFileScanner
from envi.app.fuzzy_find.utils import normalize_dir_path, pattern_to_regex
from envi.chrono_stats import ChronoStats

import os
from abc import ABC, abstractmethod
from types import SimpleNamespace


class Command(ABC):
    DEFAULT_SCAN_DIR_PATH = "."

    def __init__(self, config: Config, args: SimpleNamespace, words: list[str], after_separator: list[str] | None):
        """
        words: the positional arguments; after_separator: the words after "--", None without it.
        """
        self._config = config
        self._options = args
        self._scan_arguments = self._parse_arguments(words, after_separator)

        # Text files: no subdirectories and no binary files, by --text or by the command's own need.
        text_only = config.text or self.requires_text()

        # After the arguments: a pattern like "abc/" turns files off.
        directories_only = any(pattern.directories_only for pattern in self._scan_arguments.patterns)

        self._scan_filter = DirectoryScanFilter(
            with_files      = config.with_files and not directories_only,
            with_subdirs    = config.with_subdirs and not text_only,
            exclude_regexes = config.exclude_regexes + ([pattern_to_regex("BIN")] if text_only else []),
            include_regexes = config.include_regexes,
        )

        self._chrono_stats = ChronoStats()

    @property
    @abstractmethod
    def name(self) -> str:
        ...

    @property
    def options(self) -> SimpleNamespace:
        return self._options

    @property
    def config(self) -> Config:
        return self._config

    @property
    def scan_dir_path(self) -> str:
        return normalize_dir_path(self._scan_arguments.dir_path or Command.DEFAULT_SCAN_DIR_PATH)

    @property
    def scan_dir_prefix(self) -> str:
        """
        scan_dir_path with a trailing slash, to put before a found path.
        """
        return self.scan_dir_path if self.scan_dir_path.endswith("/") else self.scan_dir_path + "/"

    @classmethod
    def usage(cls) -> list[str]:
        """
        The forms of the command's arguments, for help and argument errors.
        """
        return ["[DIR] [PATTERN...]"]

    @classmethod
    def requires_text(cls) -> bool:
        """
        True for a command that works on text files only, e.g. grep: as if --text was given.
        """
        return False

    @property
    def chrono_stats(self) -> ChronoStats:
        return self._chrono_stats

    @abstractmethod
    def execute(self) -> None:
        ...

    def _parse_arguments(self, words: list[str], after_separator: list[str] | None) -> ScanArguments:
        """
        By default, the words are DIR and PATTERNs, see ScanArguments.
        """
        return ScanArguments(words + (after_separator or []))

    def _scan_directory(self) -> list[str]:
        if not os.path.isdir(self.scan_dir_path):
            raise FuzzyFindError(f"The specified path '{self.scan_dir_path}' is not a directory")

        scan_input = DirectoryScanInput(
            dir_path     = self.scan_dir_path,
            skip_subdirs = self.config.skip_subdirs,
        )

        directory_scan_cache = None if self.options.no_cache else self.config.scan_cache()
        if directory_scan_cache is not None:
            if self.options.invalidate:
                directory_scan_cache.remove(scan_input=scan_input)

        # Progress of a slow scan, on the terminal only.
        scan_progress = None if self.config.is_output_piped else DirectoryScanProgress()
        directory_scanner = DirectoryScanner(
            cache       = directory_scan_cache,
            on_progress = (scan_progress.update if scan_progress is not None else None),
        )

        self.chrono_stats.start("Scan directories")
        try:
            scan_result, is_scan_cached = directory_scanner.scan(scan_input=scan_input)
        finally:
            if scan_progress is not None:
                scan_progress.finish()
        self.chrono_stats.finish(str(scan_result.total_count) + (" cached" if is_scan_cached else ""))

        return self._filter_scan_result(scan_result)

    def _scan_git_files(self) -> list[str]:
        """
        For PATTERN GIT: the files that `git status` lists, instead of a directory scan. Files only.
        """
        if not os.path.isdir(self.scan_dir_path):
            raise FuzzyFindError(f"The specified path '{self.scan_dir_path}' is not a directory")

        self.chrono_stats.start("Scan git files")
        scan_result = GitFileScanner().scan(dir_path=self.scan_dir_path)
        self.chrono_stats.finish(scan_result.total_count)

        return self._filter_scan_result(scan_result)

    def _filter_scan_result(self, scan_result: DirectoryScanResult) -> list[str]:
        self.chrono_stats.start("Filter file paths")
        file_paths = self._scan_filter.apply(scan_result=scan_result)
        self.chrono_stats.finish(len(file_paths))

        return file_paths

    def _match_file_paths(self, file_paths: list[str]) -> list[MatchedFilePath]:
        """
        The paths that match all patterns, best first: by how well the fuzzy patterns match, else in path order.
        """
        self.chrono_stats.start("Pattern match")

        patterns = sorted(self._scan_arguments.patterns, key=lambda pattern: pattern.MATCH_COST)
        matchers = [pattern.build_matcher() for pattern in patterns]

        matched_file_paths: list[MatchedFilePath] = []
        for path in file_paths:
            matches: list[MatchedFilePath] = []
            for matcher in matchers:
                match = matcher.try_match(path)
                if match is None:
                    break
                matches.append(match)
            else:
                matched = self._combine_matches(path, matches)
                if matched is not None:
                    matched_file_paths.append(matched)

        # A stable sort: paths that match equally well stay in path order.
        matched_file_paths.sort(key=lambda matched: matched.distance)

        self.chrono_stats.finish(len(file_paths))

        return matched_file_paths

    @staticmethod
    def _combine_matches(path: str, matches: list[MatchedFilePath]) -> MatchedFilePath | None:
        """
        One match of a path from the matches of all patterns, or None if none of them reaches the file name.
        """
        file_name_index = path.rfind("/") + 1

        if not matches:
            # No pattern: the file name highlighted, the path order kept.
            return MatchedFilePath(
                file_path       = path,
                component_count = 0,
                subsequence     = Subsequence(indexes=list(range(file_name_index, len(path)))),
                distance        = (0, 0),
            )

        # Each pattern may match anywhere in the path, e.g. in a directory, but at least one must reach the file name.
        matched = MatchedFilePath.combined(matches)
        if matched.subsequence.last_index < file_name_index:
            return None

        return matched

    def _scan_and_match(self) -> list[MatchedFilePath]:
        if self._scan_arguments.from_git:
            file_paths = self._scan_git_files()
        else:
            file_paths = self._scan_directory()

        return self._match_file_paths(file_paths=file_paths)
