#!/usr/bin/env python3

from envi.app.fuzzy_find.directory.scan_cache import DirectoryScanCache
from envi.app.fuzzy_find.directory.scan_filter import DirectoryScanFilter
from envi.app.fuzzy_find.directory.scan_input import DirectoryScanInput
from envi.app.fuzzy_find.directory.scanner import DirectoryScanner
from envi.app.fuzzy_find.error import FuzzyFindError
from envi.app.fuzzy_find.file_classes import FILE_CLASSES, looks_like_file_class
from envi.app.fuzzy_find.file_path.matched import MatchedFilePath
from envi.app.fuzzy_find.file_path.matcher import FilePathMatcher
from envi.app.fuzzy_find.file_path.matcher_fuzzy import FilePathMatcherFuzzy
from envi.app.fuzzy_find.file_path.matcher_regex import FilePathMatcherRegex
from envi.app.fuzzy_find.globs import looks_like_glob
from envi.app.fuzzy_find.grep.file_grepper import FileGrepper
from envi.app.fuzzy_find.grep.options import GrepOptions
from envi.app.fuzzy_find.utils import normalize_dir_path, pattern_to_regex, split_string
from envi.args.argument_parser import COMPLETE_OPTION
from envi.chrono_stats import ChronoStats
from envi.term.colors import BOLD, RED
from envi.term.status_line import StatusLine
import envi.args as ap
import envi.debug as debug

import os
import shutil
import subprocess
import sys
from abc import ABC, abstractmethod
from types import SimpleNamespace
from typing import override


PROGRAM = "fuzzy_find"

# Separates DIR and PATTERN from the grep patterns, or from MATCH REPLACEMENT.
SEPARATOR = "--"


def choose_option(options: list[str], total_count: int, allow_all: bool) -> int | None:
    """
    Returns an index in `options` of a selected option, or -1 if select all, or None if nothing selected
    """
    option_count = len(options)

    if option_count == 0:
        return None
    elif option_count == 1:
        return 0

    def print_options() -> None:
        print()

        for i in range(option_count):
            print(f"{i + 1}) {options[i]}")

        if total_count > option_count:
            print(f"... {total_count - option_count} more ...")

        print()

    while True:
        print_options()

        if allow_all:
            prompt_all = ", or 'a' to use all"
        else:
            prompt_all = ""

        try:
            user_input = input(f"Which one from 1 to {option_count}{prompt_all}, or 'q' to quit: ")
        except EOFError:
            print()
            return None

        if user_input.lower() == "q":
            return None

        if allow_all and user_input.lower() == "a":
            return -1

        try:
            chosen = int(user_input)
            if 1 <= chosen <= option_count:
                return chosen - 1
            else:
                print()
                print(f"Dude, an option from 1 to {option_count} :/")
        except ValueError:
            print()
            print("Dude, a numeric option! :/")

"""
TODO:
    (+) Add env var FUZZY_CACHE_DIR_PATH - Specify directory scan cache dir and enable caching
    (+) Add env var FUZZY_CACHE_MIN_ENTRIES - Minimum entries in a directory scan to save in cache
    (+) Add env var FUZZY_CACHE_MIN_DURATION - Minimum duration in seconds (floating point) of a directory scan to save in cache
    (+) Add env var FUZZY_CACHE_MAX_LIFETIME - Maximum lifetime of cached directory scans
    (+) Add env var FUZZY_EXCLUDE_SUBDIRS - Colon-separated strings (".git:.svn:__pycache__")
    (+) Add env var FUZZY_EXCLUDE_GLOBS - Colon-separated strings ("*.pyc:*.so:*.swp")
    (+) Add env var FUZZY_SEARCH_DEBUG - Boolean, to force --debug
    (+) Add program option --skip DIR1:DIR2
    (+) Add program option --without GLOB1:GLOB2
    (+) Add program option --only GLOB1:GLOB2
    (+) Add program option -x,--invalidate - Invalidate cached directory scan before search
    (+) Add program option --all - Disable env vars FUZZY_EXCLUDE_SUBDIRS and FUZZY_EXCLUDE_GLOBS
    (+) Add file classes:
        CPP   - C/C++ source files (*.h, *.c, *.hpp, *.cpp, *.ipp, *.tcc)
        PERL  - Perl source files (*.pl, *.pm)
        PY    - Python source files (*.py)
        JAVA  - Java source files (*.java)
        CMAKE - Files CMakeLists.txt
        DOT   - Files starting with a dot (".*") - support for both: --skip DOT and --without DOT
    (+) Allow file classes in PATTERN program argument
    (+) Set default PATTERN=* if program argument is omitted
    (+) Add program option --text to exclude binary file extensions (*.class, ...)
    (+) For --command=vim force --text by default
    (+) Add support for multi-value program options: "--only *.py --only *.pl"
    (+) Add support for long name aliases in program options: "-i,--include,--only"
    (+) Fix program option short name issue if one option is a prefix of another: -n and -nc (-nc can fail)
    (+) Add command `touch` - Create a new file with a given name in the same directory as matched files
    (+) Add command `grep` - grepf
    (+) Change -i to --ignore-case, use -I and -E for --include and --exclude
    (+) Add argument separator "--" for commands `grep` and `grepvim`: DIR PATTERN ~ GREP_PATTERN...
    (+) Add program option --color=(auto|never|always)
    (+) Rename `exclude_subdirs` to `skip_subdirs`
    (+) Add support for globs in `skip_subdirs`: ".*"
    (+) Change the order of Command parameters to (config: Config, arg_parser: ap.ArgParser), use `def options()` instead of `def arg_parser()`
    (+) Autodetect if `find` command is piped to suppress output colorizing
    (+) Autodetect if `grep` command is piped to suppress output colorizing
    (+) Print debug info to stderr
    (+) Add support for -v in grep: `class parser ^arg ~arg arg~`
    (+) Add support for {...} or [...] in grep: `{class} parser` - matches the whole word "class" and any word "parser"
    (+) Create a `vim` function that tries to parse single-argument call after `grep` with an argument in format "/FILE/PATH:LINE_NO:"
    (+) Typical usage of `grepf` is like standard `grep`: two-argument call `grepf PATTERN DIR/`

    ??? Add env var FUZZY_MAX_DISTANCE - Maximum difference between the subsequence distance and the length of pattern

    ??? Add support for regex patterns with "/": "*search*/*.py"
    ??? Add support for regex patterns with "**": "lib/**/*.py"

    ??? Add support for --command=replace - Show found files and ask for confirmation!!!

    (+) Do not follow directory symlinks: /usr/bin/X11 -> . = /usr/bin/X11/X11/X11/X11/...

    ??? Add option --exec "shell command": `ff --exec touch {}/new_file.py`
        "{}/" - expands to matched file directories
        "{}"  - expands to matched file pathes

    ??? Add multi-choice version of --exec: select multiple options, then 'x' to execute or 'q' to quit
    ??? Add mode of printing grepped files in --command=grep ("DONE/TOTAL - CURRENT_FILE_PATH" - to watch the progress)

    ??? Print progress of directory scan if it's taking too long

    ??? Add pattern for "git-modified" files (staged, modified, added, deleted - to revert, etc.)
        `git diff --cached --name-status`
        A  new_file.txt
        M  modified_file.txt
        D  deleted_file.txt

        A: Added
        M: Modified
        D: Deleted
        R: Renamed
        C: Copied

    ??? Add curses interface for interactive `find` command: open with vim, git stuff (diff, add, revert [Are you sure? y/N])

    ??? If program arguments are incorrect print help about specified --command

    ??? Add dynamic cache-invalidation algorithm (based on mtime of the directory and subdirs)
    ??? Add program option --cache-info - Print value of FUZZY_CACHE_DIR_PATH, total file count and total size
    ??? Add program option --clear-cache - Remove all cached directory scans
    ??? Add program option --binary to include binary files
    ??? Compress cached directory scan files (deflation ~80%)
"""


class Config:
    def __init__(self, args: SimpleNamespace, command_class: type["Command"]):
        self.cache_dir_path = os.getenv("FUZZY_CACHE_DIR_PATH")
        self.cache_min_entries = self._get_env_int("FUZZY_CACHE_MIN_ENTRIES")
        self.cache_min_duration = self._get_env_float("FUZZY_CACHE_MIN_DURATION")
        self.cache_max_lifetime = self._get_env_float("FUZZY_CACHE_MAX_LIFETIME")

        if args.all:
            self.skip_subdirs: list[str] = []
            self.exclude_globs: list[str] = []
        else:
            self.skip_subdirs = split_string(os.getenv("FUZZY_SKIP_SUBDIRS"), ":")
            self.exclude_globs = split_string(os.getenv("FUZZY_EXCLUDE_GLOBS"), ":")

        self.skip_subdirs.extend(self._split_strings(args.skip, ":"))
        self.exclude_globs.extend(self._split_strings(args.exclude, ":"))

        if args.text or command_class.requires_text():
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

        if args.text:
            self.with_subdirs = False

        self.is_output_piped = not sys.stdout.isatty()

        match args.color:
            case "auto":
                self.colorize_output = not self.is_output_piped
            case "never":
                self.colorize_output = False
            case _:
                self.colorize_output = True

        self.debug = (args.debug or (self._get_env_int("FUZZY_SEARCH_DEBUG") or 0) != 0) and not self.is_output_piped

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


def is_dir(s: str) -> bool:
    return os.path.isdir(s)


def split_dir_and_pattern(words: list[str], command_name: str) -> tuple[str | None, str | None]:
    """
    (DIR, PATTERN) from 0, 1 or 2 words. DIR is the word that is a directory,
    whichever comes first: a single word is DIR if it's a directory, else PATTERN.
    """
    match len(words):
        case 0:
            return (None, None)
        case 1:
            return (words[0], None) if is_dir(words[0]) else (None, words[0])
        case 2:
            for index, word in enumerate(words):
                if is_dir(word):
                    return (word, words[1 - index])
            raise FuzzyFindError(f"Neither '{words[0]}' nor '{words[1]}' is a directory")
        case _:
            raise FuzzyFindError(f"Too many arguments for command `{command_name}`: {words}")


class Command(ABC):
    DEFAULT_SCAN_DIR_PATH = "."
    DEFAULT_SCAN_PATTERN = "*"

    def __init__(self, config: Config, args: SimpleNamespace, words: list[str], after_separator: list[str] | None):
        """words: the positional arguments; after_separator: the words after "--", None without it."""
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

        scan_filter = DirectoryScanFilter(
            with_files=self.with_files,
            with_subdirs=self.with_subdirs,
            exclude_regexes=self.config.exclude_regexes,
            include_regexes=self.config.include_regexes,
        )

        self.chrono_stats.start("Filter file paths")
        file_paths = scan_filter.apply(scan_result=scan_result)
        self.chrono_stats.finish(str(len(file_paths)))

        return file_paths

    def _match_file_paths(self, file_paths: list[str]) -> list[MatchedFilePath]:
        matcher = self._build_file_path_matcher()

        self.chrono_stats.start("Pattern match")
        matched_file_paths = matcher.match(file_paths=file_paths)
        self.chrono_stats.finish(len(file_paths))

        return matched_file_paths

    def _scan_and_match(self) -> list[MatchedFilePath]:
        return self._match_file_paths(
            file_paths=self._scan_directory(),
        )

    def _build_file_path_matcher(self) -> FilePathMatcher:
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


class CommandFind(Command):
    @property
    @override
    def name(self) -> str:
        return "find"

    @override
    def execute(self) -> None:
        matched_files = self._scan_and_match()

        max_results = self.options.max_results
        count = min(len(matched_files), max_results if max_results is not None else len(matched_files))

        def colorized(matched_file: MatchedFilePath) -> str:
            return matched_file.colorized_file_path(color=BOLD + RED)

        def plain(matched_file: MatchedFilePath) -> str:
            return matched_file.file_path

        get_file_path = (colorized if self.config.colorize_output else plain)

        for i in range(count):
            matched_file = matched_files[i]

            is_dir = os.path.isdir(self.scan_dir_prefix + matched_file.file_path)
            print(self.scan_dir_prefix + get_file_path(matched_file) + ("/" if is_dir else ""))

        if not self.config.is_output_piped:
            if count < len(matched_files):
                print(f"... {len(matched_files) - count} more ...")

        debug.log("")
        debug.log(self.chrono_stats.to_string())


class CommandVim(Command):
    @property
    @override
    def name(self) -> str:
        return "vim"

    @property
    @override
    def with_subdirs(self) -> bool:
        return False

    @classmethod
    @override
    def requires_text(cls) -> bool:
        return True

    @override
    def execute(self) -> None:
        matched_files = self._scan_and_match()
        if len(matched_files) == 0:
            print("No matched files found")
            return

        MAX_RESULTS = 9
        count = min(len(matched_files), MAX_RESULTS)

        index = choose_option(
            options=[self.scan_dir_prefix + matched_files[i].colorized_file_path(color=BOLD + RED) for i in range(count)],
            total_count=len(matched_files),
            allow_all=True,
        )

        def file_path(index: int) -> str:
            return os.path.join(self.scan_dir_path, matched_files[index].file_path)

        if index is not None:
            if index >= 0:
                subprocess.run(["vim", file_path(index)])
            elif index == -1:
                subprocess.run(["vim", "-p", *(file_path(i) for i in range(count))])


class CommandTouch(Command):
    @property
    @override
    def name(self) -> str:
        return "touch"

    @property
    @override
    def file_name_required(self) -> bool:
        return False

    @override
    def execute(self) -> None:
        matched_files = self._scan_and_match()

        matched_dirs: list[str] = []
        def add_dir(dir_path: str) -> None:
            if dir_path not in matched_dirs:
                matched_dirs.append(dir_path)

        for matched_file in matched_files:
            file_path = self.scan_dir_prefix + matched_file.file_path
            if os.path.isdir(file_path):
                add_dir(file_path)
            elif os.path.isfile(file_path):
                add_dir(os.path.dirname(file_path))

        if len(matched_dirs) == 0:
            print("No matched files found")
            return

        MAX_RESULTS = 9
        count = min(len(matched_dirs), MAX_RESULTS)

        index = choose_option(
            options=[os.path.join(matched_dirs[i], self._touch_file_name) for i in range(count)],
            total_count=len(matched_dirs),
            allow_all=False,
        )

        if index is not None:
            touch_file_path = os.path.join(matched_dirs[index], self._touch_file_name)
            print(f"$ touch {touch_file_path}")
            subprocess.run(["touch", touch_file_path])

    @override
    def _parse_arguments(self, words: list[str], after_separator: list[str] | None) -> None:
        """
        [PATTERN/]FILE_NAME, DIR [PATTERN/]FILE_NAME, or DIR PATTERN FILE_NAME
        with DIR and PATTERN in either order.
        """
        words = words + (after_separator or [])

        match len(words):
            case 0:
                raise FuzzyFindError("Command `touch` requires at least one argument (new file name)")
            case 1:
                pattern_and_file = words[0]
            case 2:
                self._scan_dir_path = words[0]
                pattern_and_file = words[1]
            case 3:
                self._scan_dir_path, self._scan_pattern = split_dir_and_pattern(words[:2], self.name)
                self._touch_file_name = words[2]
                return
            case _:
                raise FuzzyFindError(f"Too many arguments for command `touch`: {words}")

        if "/" in pattern_and_file:
            self._scan_pattern, self._touch_file_name = pattern_and_file.rsplit("/", maxsplit=1)
        else:
            self._touch_file_name = pattern_and_file

        if self._touch_file_name == "":
            raise FuzzyFindError(f"No file name in '{pattern_and_file}'")


class CommandGrep(Command):
    @property
    @override
    def name(self) -> str:
        return "grep"

    @property
    @override
    def with_subdirs(self) -> bool:
        return False

    @classmethod
    @override
    def requires_text(cls) -> bool:
        return True

    @override
    def _parse_arguments(self, words: list[str], after_separator: list[str] | None) -> None:
        """
        [DIR] [PATTERN] -- GREP_PATTERN..., or GREP_PATTERN [DIR] [PATTERN]
        with DIR and PATTERN in either order.
        """
        if after_separator is not None:
            if len(after_separator) == 0:
                raise FuzzyFindError(f"Command `{self.name}` requires at least one grep pattern")

            self._scan_dir_path, self._scan_pattern = split_dir_and_pattern(words, self.name)
            self._grep_patterns = after_separator

        else:
            if len(words) == 0:
                raise FuzzyFindError(f"Command `{self.name}` requires at least one argument")
            if len(words) > 3:
                raise FuzzyFindError(f"Too many arguments for command `{self.name}`: Use -- to specify multiple grep patterns")

            self._grep_patterns = [words[0]]
            self._scan_dir_path, self._scan_pattern = split_dir_and_pattern(words[1:], self.name)

    def _build_file_grepper(self) -> FileGrepper:
        return FileGrepper(
            patterns=self._grep_patterns,
            grep_options=GrepOptions(
                ignore_case=self.options.ignore_case,
                whole_words=self.options.words,
            ),
        )

    @override
    def execute(self) -> None:
        # TODO: Print grep_patterns and all other arguments if self.options.debug==True

        matched_files = self._scan_and_match()
        if len(matched_files) == 0:
            return

        file_grepper = self._build_file_grepper()

        # Progress on the terminal only, never into a pipe.
        status_line = None if self.config.is_output_piped else StatusLine(message="", progress_total=len(matched_files))

        for index, matched_file in enumerate(matched_files):
            file_path = self.scan_dir_prefix + matched_file.file_path

            if status_line is not None:
                status_line.update(message=f"{file_path}", progress_count=index + 1)

            if os.path.isdir(file_path):
                continue

            file_grepper.execute_and_print(file_path, colorize=self.config.colorize_output)

        if status_line is not None:
            status_line.finish()


class CommandGrepVim(CommandGrep):
    @property
    @override
    def name(self) -> str:
        return "grepvim"

    @override
    def execute(self) -> None:
        # TODO: Print grep_patterns and all other arguments if self.options.debug==True

        matched_files = self._scan_and_match()
        if len(matched_files) == 0:
            return

        file_grepper = self._build_file_grepper()

        MAX_RESULTS = 9
        MAX_LINES = 3

        grepped_files = []
        for matched_file in matched_files:
            file_path = self.scan_dir_prefix + matched_file.file_path
            if os.path.isdir(file_path):
                continue

            matched_lines = file_grepper.execute(file_path, max_lines=MAX_LINES)
            if len(matched_lines) == 0:
                continue

            grepped_files.append((matched_file, matched_lines))

        count = min(len(grepped_files), MAX_RESULTS)

        def build_option(index: int) -> str:
            (matched_file, matched_lines) = grepped_files[index]
            result = self.scan_dir_prefix + matched_file.colorized_file_path(color=BOLD)

            assert len(matched_lines) <= MAX_LINES

            for matched_line in matched_lines:
                result += "\n" + "       " + file_grepper.colorized_line(line_no=matched_line.line_no, content=matched_line.content)

            return result + "\n"

        index = choose_option(
            options=[build_option(i) for i in range(count)],
            total_count=len(grepped_files),
            allow_all=True,
        )

        def file_path(index: int) -> str:
            return os.path.join(self.scan_dir_path, grepped_files[index][0].file_path)

        def file_line(index: int) -> int | None:
            return grepped_files[index][1][0].line_no

        if index is not None:
            if index >= 0:
                subprocess.run(["vim", file_path(index), f"+{file_line(index)}"])
            elif index == -1:
                command = ["vim", "-p"]
                command.extend([file_path(0), f"+{file_line(0)}"])
                for i in range(1, count):
                    command.extend(["-c", f":tabnew {file_path(i)}", "-c", f":{file_line(i)}"])
                command.extend(["-c", "tabfirst"])

                subprocess.run(command)


class CommandReplace(Command):
    @property
    @override
    def name(self) -> str:
        return "replace"

    @property
    @override
    def with_subdirs(self) -> bool:
        return False

    @classmethod
    @override
    def requires_text(cls) -> bool:
        return True

    @override
    def _parse_arguments(self, words: list[str], after_separator: list[str] | None) -> None:
        """
        [DIR] [PATTERN] -- MATCH REPLACEMENT, or [DIR] [PATTERN] MATCH REPLACEMENT
        with DIR and PATTERN in either order.
        """
        if after_separator is not None:
            if len(after_separator) != 2:
                raise FuzzyFindError(f"Command `{self.name}` requires a match and a replacement string")

            self._scan_dir_path, self._scan_pattern = split_dir_and_pattern(words, self.name)
            self._string_match, self._string_replace = after_separator

        else:
            if len(words) < 2:
                raise FuzzyFindError(f"Command `{self.name}` requires at least two arguments (match and replacement)")
            if len(words) > 4:
                raise FuzzyFindError(f"Too many arguments for command `{self.name}`")

            self._string_match, self._string_replace = words[-2:]
            self._scan_dir_path, self._scan_pattern = split_dir_and_pattern(words[:-2], self.name)

    @override
    def execute(self) -> None:
        matched_files = self._scan_and_match()
        if len(matched_files) == 0:
            return

        file_grepper = FileGrepper(
            patterns=[self._string_match],
            grep_options=GrepOptions(
                ignore_case=False,
                whole_words=False,
            ),
        )

        # Progress on the terminal only, never into a pipe.
        status_line = None if self.config.is_output_piped else StatusLine(message="", progress_total=len(matched_files))

        for index, matched_file in enumerate(matched_files):
            file_path = self.scan_dir_prefix + matched_file.file_path

            if status_line is not None:
                status_line.update(message=f"{file_path}", progress_count=index + 1)

            if os.path.isdir(file_path):
                continue

            matched_lines = file_grepper.execute(file_path=file_path, max_lines=1)
            if len(matched_lines) > 0:
                self.file_replace(
                    input_file_path=file_path,
                    pattern=self._string_match,
                    replacement=self._string_replace,
                )

        if status_line is not None:
            status_line.finish()

    def file_replace(self, input_file_path: str, pattern: str, replacement: str) -> None:
        temp_no = 1
        while os.path.exists(f"{input_file_path}.{temp_no}"):
            temp_no += 1

        output_file_path = f"{input_file_path}.{temp_no}"

        try:
            # newline="": line endings, e.g. "\r\n", stay as they are.
            with open(input_file_path, "r", encoding="utf-8", newline="") as input_file, \
                 open(output_file_path, "w", encoding="utf-8", newline="") as output_file:
                line_no = 0
                for input_line in input_file:
                    line_no += 1
                    output_line = input_line.replace(pattern, replacement)
                    output_file.write(output_line)
                    if output_line != input_line:
                        print(f"{input_file_path}:{line_no}:{output_line}", end="" if output_line.endswith("\n") else "\n")

            # The new file gets the old one's permissions, e.g. stays executable.
            shutil.copymode(input_file_path, output_file_path)
            os.replace(output_file_path, input_file_path)
        except (OSError, UnicodeDecodeError) as e:
            print(f"File '{input_file_path}' was not changed: {e}")
            if os.path.exists(output_file_path):
                os.remove(output_file_path)


# Name: (class, description), for -c/--command.
COMMANDS: dict[str, tuple[type[Command], str]] = {
    "find":    (CommandFind,    "Print the found files"),
    "vim":     (CommandVim,     "Open a found file in vim"),
    "touch":   (CommandTouch,   "Create a file in the directory of a found file"),
    "grep":    (CommandGrep,    "Print the lines of the found files that match"),
    "grepvim": (CommandGrepVim, "Open a found file in vim at a matching line"),
    "replace": (CommandReplace, "Replace a string in the found files"),
}

DESC = """\
Find files by a fuzzy pattern, and print, open, grep or change them.

Arguments of the commands, DIR and PATTERN in either order:
  find, vim      [DIR] [PATTERN]
  touch          [DIR] [PATTERN/]FILE_NAME, or DIR PATTERN FILE_NAME
  grep, grepvim  GREP_PATTERN [DIR] [PATTERN], or [DIR] [PATTERN] -- GREP_PATTERN...
  replace        [DIR] [PATTERN] MATCH REPLACEMENT

PATTERN, by default *:
  abc    Fuzzy case-insensitive match, e.g. 'A/backup'
  /abc   Fuzzy match, file names only
  abc/   Fuzzy match, only directories
  *.py   Glob, matches file names only
  PY     A file class, see below

GREP_PATTERN:
  abc               Lines with abc; * and ? are globs
  ^abc, ~abc, abc~  Lines without abc
  [abc], {abc}      The whole word abc"""


def build_argument_parser() -> ap.ArgumentParser:
    epilog = "File classes:\n" + "\n".join(f"  {name}" for name in FILE_CLASSES) + """

Environment:
  FUZZY_CACHE_DIR_PATH      Directory for cached scans; no caching without it
  FUZZY_CACHE_MIN_ENTRIES   Cache a scan with at least this many entries
  FUZZY_CACHE_MIN_DURATION  Cache a scan that took at least this many seconds
  FUZZY_CACHE_MAX_LIFETIME  Use a cached scan for at most this many seconds
  FUZZY_SKIP_SUBDIRS        Subdirectories not to scan, e.g. .git:__pycache__
  FUZZY_EXCLUDE_GLOBS       Files to leave out, e.g. *.pyc:*.so
  FUZZY_SEARCH_DEBUG        1 for --debug"""

    return ap.ArgumentParser(
        program   = PROGRAM,
        desc      = DESC,
        epilog    = epilog,
        arguments = [
            ap.ArgumentDesc(
                name     = "ARG",
                type_    = ap.ArgumentType.Directory(),
                default  = None,
                multiple = True,
                desc     = "DIR, PATTERN and the command's own arguments, see above",
            ),
        ],
        options   = [
            ap.OptionDesc("-c,--command",     ap.ArgumentType.Select(COMMANDS), default="find", desc="Command to execute"),
            ap.OptionDesc("-f,--files",       ap.ArgumentType.Flag,                             desc="Match regular files only (no subdirs)"),
            ap.OptionDesc("-d,--directories", ap.ArgumentType.Flag,                             desc="Match subdirectories only (no regular files)"),
            ap.OptionDesc("-s,--skip",        ap.ArgumentType.String,  default=None, multiple=True, desc="Subdirectories not to scan, colon-separated"),
            ap.OptionDesc("-I,--include",     ap.ArgumentType.String,  default=None, multiple=True, desc="File globs to include in search result, colon-separated"),
            ap.OptionDesc("-E,--exclude",     ap.ArgumentType.String,  default=None, multiple=True, desc="File globs to exclude from search result, colon-separated"),
            ap.OptionDesc("--text",           ap.ArgumentType.Flag,                             desc="Exclude non-text file extensions, force --files"),
            ap.OptionDesc("--all",            ap.ArgumentType.Flag,                             desc="Disregard FUZZY_SKIP_SUBDIRS and FUZZY_EXCLUDE_GLOBS"),
            ap.OptionDesc("-i,--ignore-case", ap.ArgumentType.Flag,                             desc="Ignore case in grep"),
            ap.OptionDesc("-w,--words",       ap.ArgumentType.Flag,                             desc="Match whole words only in grep"),
            ap.OptionDesc("-n,--max-results", ap.ArgumentType.Integer, default=None,            desc="Limit the number of printed files"),
            ap.OptionDesc("-C,--no-cache",    ap.ArgumentType.Flag,                             desc="Disable cached directory scans"),
            ap.OptionDesc("-x,--invalidate",  ap.ArgumentType.Flag,                             desc="Invalidate cached directory scan"),
            ap.OptionDesc("--color",          ap.ArgumentType.Select({"auto": "auto", "never": "never", "always": "always"}),
                                                                               default="auto",  desc="Colorize the output"),
            ap.OptionDesc("-D,--debug",       ap.ArgumentType.Flag,                             desc="Print debug information about each search"),
        ],
    )


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]

    arg_parser = build_argument_parser()

    # The words after "--" are the command's, e.g. grep patterns; envi.args only ends options there.
    after_separator = None
    if COMPLETE_OPTION not in argv and SEPARATOR in argv:
        index = argv.index(SEPARATOR)
        argv, after_separator = argv[:index], argv[index + 1:]

    args = arg_parser.parse_or_exit(argv)
    command_class: type[Command] = args.command

    try:
        config = Config(args=args, command_class=command_class)
        debug.set_enabled(config.debug)

        command = command_class(config=config, args=args, words=args.arg or [], after_separator=after_separator)
        command.execute()
    except (FuzzyFindError, OSError) as e:
        print(f"{PROGRAM}: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print()
        return 130

    return 0


if __name__ == "__main__":
    sys.exit(main())
