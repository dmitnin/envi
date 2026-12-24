from envi.app.fuzzy_find.error import FuzzyFindError
from envi.app.fuzzy_find.utils import pattern_to_regex, split_string

import os
import sys
from types import SimpleNamespace


class Config:
    """
    The options and the ENVI_FFIND_* environment variables, checked and combined.
    """

    def __init__(self, args: SimpleNamespace, requires_text: bool):
        self.cache_dir_path = os.getenv("ENVI_FFIND_CACHE_DIR")
        self.cache_min_entries = self._get_env_int("ENVI_FFIND_CACHE_MIN_ENTRIES")
        self.cache_min_duration = self._get_env_float("ENVI_FFIND_CACHE_MIN_DURATION")
        self.cache_max_lifetime = self._get_env_float("ENVI_FFIND_CACHE_MAX_LIFETIME")

        if args.all:
            self.skip_subdirs: list[str] = []
            self.exclude_globs: list[str] = []
        else:
            self.skip_subdirs = split_string(os.getenv("ENVI_FFIND_SKIP_SUBDIRS"), ":")
            self.exclude_globs = split_string(os.getenv("ENVI_FFIND_EXCLUDE_GLOBS"), ":")

        self.skip_subdirs.extend(self._split_strings(args.skip, ":"))
        self.exclude_globs.extend(self._split_strings(args.exclude, ":"))

        if args.text or requires_text:
            self.exclude_globs.append("BIN")

        self.include_globs = self._split_strings(args.include, ":")

        self.exclude_regexes = [pattern_to_regex(g) for g in self.exclude_globs]
        self.include_regexes = [pattern_to_regex(g) for g in self.include_globs]

        self.with_files = True
        self.with_subdirs = True
        if args.files and args.directories:
            raise FuzzyFindError("Cannot use option --files together with --directories")
        elif args.files:
            self.with_subdirs = False
        elif args.directories:
            self.with_files = False

        # Text files: no subdirectories, as with --files.
        if args.text or requires_text:
            self.with_subdirs = False

        self.is_output_piped = not sys.stdout.isatty()

        match args.color:
            case "auto":
                self.colorize_output = not self.is_output_piped
            case "never":
                self.colorize_output = False
            case _:
                self.colorize_output = True

        self.debug = (args.debug or (self._get_env_int("ENVI_FFIND_DEBUG") or 0) != 0) and not self.is_output_piped

    def _split_strings(self, strings: list[str] | None, separator: str) -> list[str]:
        return [
            item
                for s in strings or []
                    for item in split_string(s, separator)
        ]

    def _get_env_int(self, name: str) -> int | None:
        value = os.getenv(name)
        if value is None:
            return None

        try:
            return int(value)
        except ValueError:
            raise FuzzyFindError(f"Invalid value of env variable {name}={value} - Integer is expected") from None

    def _get_env_float(self, name: str) -> float | None:
        value = os.getenv(name)
        if value is None:
            return None

        try:
            return float(value)
        except ValueError:
            raise FuzzyFindError(f"Invalid value of env variable {name}={value} - Numeric is expected") from None
