from envi.app.fuzzy_find.command.utils import split_dir_and_pattern
from envi.app.fuzzy_find.config import Config
from envi.app.fuzzy_find.directory.scan_cache import DirectoryScanCache
from envi.app.fuzzy_find.directory.scan_filter import DirectoryScanFilter
from envi.app.fuzzy_find.directory.scan_input import DirectoryScanInput
from envi.app.fuzzy_find.directory.scanner import DirectoryScanner
from envi.app.fuzzy_find.error import FuzzyFindError
from envi.app.fuzzy_find.file_classes import GIT_FILE_CLASS, looks_like_file_class
from envi.app.fuzzy_find.file_path.matched import MatchedFilePath
from envi.app.fuzzy_find.file_path.matcher import FilePathMatcher
from envi.app.fuzzy_find.file_path.matcher_fuzzy import FilePathMatcherFuzzy
from envi.app.fuzzy_find.file_path.matcher_regex import FilePathMatcherRegex
from envi.app.fuzzy_find.git_file.scanner import GitFileScanner
from envi.app.fuzzy_find.globs import looks_like_glob
from envi.app.fuzzy_find.utils import normalize_dir_path, pattern_to_regex
from envi.chrono_stats import ChronoStats

import os
import re
from abc import ABC, abstractmethod
from types import SimpleNamespace


class Command(ABC):
    DEFAULT_SCAN_DIR_PATH = "."
    DEFAULT_SCAN_PATTERN = "*"

    def __init__(self, config: Config, args: SimpleNamespace, words: list[str], after_separator: list[str] | None):
        """
        words: the positional arguments; after_separator: the words after "--", None without it.
        """
        self._config = config
        self._options = args
        self._scan_dir_path: str | None = None
        self._scan_pattern: str | None = None
        self._parse_arguments(words, after_separator)
        self._with_files = config.with_files
        self._with_subdirs = config.with_subdirs
        self._file_name_only = False

        if self._scan_pattern is not None:
            # "/pattern" - match file_name_only=True
            if self._scan_pattern.startswith("/"):
                self._scan_pattern = self._scan_pattern.lstrip("/")
                self._file_name_only = True

            # "pattern/" - match only subdirs
            if self._scan_pattern.endswith("/"):
                self._scan_pattern = self._scan_pattern.rstrip("/")
                self._with_files = False

            if self._scan_pattern == "":
                self._scan_pattern = None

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
        return normalize_dir_path(self._scan_dir_path or Command.DEFAULT_SCAN_DIR_PATH)

    @property
    def scan_dir_prefix(self) -> str:
        """scan_dir_path with a trailing slash, to put before a found path."""
        return self.scan_dir_path if self.scan_dir_path.endswith("/") else self.scan_dir_path + "/"

    @property
    def scan_pattern(self) -> str:
        return self._scan_pattern or Command.DEFAULT_SCAN_PATTERN

    @property
    def with_files(self) -> bool:
        return self._with_files

    @property
    def with_subdirs(self) -> bool:
        return self._with_subdirs

    @property
    def file_name_only(self) -> bool:
        return self._file_name_only

    @property
    def file_name_required(self) -> bool:
        return True

    @classmethod
    def requires_text(cls) -> bool:
        return False

    @property
    def chrono_stats(self) -> ChronoStats:
        return self._chrono_stats

    @abstractmethod
    def execute(self) -> None:
        ...

    def _parse_arguments(self, words: list[str], after_separator: list[str] | None) -> None:
        """
        By default, parse 0, 1 or 2 arguments to get (scan_dir_path, scan_pattern)
        """
        self._scan_dir_path, self._scan_pattern = split_dir_and_pattern(words + (after_separator or []), self.name)

    def _build_scan_filter(self) -> DirectoryScanFilter:
        return DirectoryScanFilter(
            with_files=self.with_files,
            with_subdirs=self.with_subdirs,
            exclude_regexes=self.config.exclude_regexes,
            include_regexes=self.config.include_regexes,
        )

    def _scan_directory(self) -> list[str]:
        if not os.path.isdir(self.scan_dir_path):
            raise FuzzyFindError(f"The specified path '{self.scan_dir_path}' is not a directory")

        scan_input = DirectoryScanInput(
            dir_path=self.scan_dir_path,
            skip_subdirs=self.config.skip_subdirs,
        )

        directory_scan_cache = None
        if not self.options.no_cache and self.config.cache_dir_path is not None:
            directory_scan_cache = DirectoryScanCache(
                cache_dir_path=self.config.cache_dir_path,
                cache_min_entries=self.config.cache_min_entries,
                cache_min_duration=self.config.cache_min_duration,
                cache_max_lifetime=self.config.cache_max_lifetime,
            )

            if self.options.invalidate:
                directory_scan_cache.remove(scan_input=scan_input)

        directory_scanner = DirectoryScanner(cache=directory_scan_cache)

        self.chrono_stats.start("Scan directories")
        scan_result, is_scan_cached = directory_scanner.scan(scan_input=scan_input)
        self.chrono_stats.finish(str(scan_result.total_count) + (" cached" if is_scan_cached else ""))

        scan_filter = self._build_scan_filter()

        self.chrono_stats.start("Filter file paths")
        file_paths = scan_filter.apply(scan_result=scan_result)
        self.chrono_stats.finish(str(len(file_paths)))

        return file_paths

    def _scan_git_files(self) -> list[str]:
        """
        For PATTERN GIT: the files that `git status` lists, instead of a directory scan. Files only.
        """
        if not os.path.isdir(self.scan_dir_path):
            raise FuzzyFindError(f"The specified path '{self.scan_dir_path}' is not a directory")

        self.chrono_stats.start("Scan git files")
        scan_result = GitFileScanner().scan(dir_path=self.scan_dir_path)
        self.chrono_stats.finish(scan_result.total_count)

        scan_filter = self._build_scan_filter()

        self.chrono_stats.start("Filter file paths")
        file_paths = scan_filter.apply(scan_result=scan_result)
        self.chrono_stats.finish(len(file_paths))

        return file_paths

    def _match_file_paths(self, file_paths: list[str]) -> list[MatchedFilePath]:
        matcher = self._build_file_path_matcher()

        self.chrono_stats.start("Pattern match")
        matched_file_paths = matcher.match(file_paths=file_paths)
        self.chrono_stats.finish(len(file_paths))

        return matched_file_paths

    def _scan_and_match(self) -> list[MatchedFilePath]:
        if self.scan_pattern == GIT_FILE_CLASS:
            file_paths = self._scan_git_files()
        else:
            file_paths = self._scan_directory()

        return self._match_file_paths(file_paths=file_paths)

    def _build_file_path_matcher(self) -> FilePathMatcher:
        if self.scan_pattern == GIT_FILE_CLASS:
            # Every path from git matches: highlight the file name, as for other file classes.
            return FilePathMatcherRegex(regex=re.compile(""))

        if looks_like_glob(self.scan_pattern) or looks_like_file_class(self.scan_pattern):
            return FilePathMatcherRegex(
                regex=pattern_to_regex(self.scan_pattern, ignore_case=True),
            )
        else:
            return FilePathMatcherFuzzy(
                pattern=self.scan_pattern,
                file_name_only=self.file_name_only,
                file_name_required=self.file_name_required,
            )
