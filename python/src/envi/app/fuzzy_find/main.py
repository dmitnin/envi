"""
fuzzy_find: find files by a fuzzy pattern, and print, open, grep or change
them. Run through the aliases ff, vf, grepf, grepvim, replacef of static/bashrc.sh,
each with its -c COMMAND. See TODO.md for ideas.
"""

from envi.app.fuzzy_find.command.base import Command
from envi.app.fuzzy_find.commands import COMMANDS
from envi.app.fuzzy_find.config import Config
from envi.app.fuzzy_find.error import FuzzyFindArgumentError, FuzzyFindError
from envi.app.fuzzy_find.file_classes import FILE_CLASSES, GIT_FILE_CLASS
from envi.args.argument_parser import COMPLETE_OPTION, EXIT_USAGE
import envi.args as ap
import envi.debug as debug

import os
import sys

try:
    # Importing readline gives input() line editing: arrow keys, history.
    import readline  # noqa: F401  # pyright: ignore[reportUnusedImport]
except ImportError:
    pass


PROGRAM = "fuzzy_find"

# 128 + SIGPIPE, as for a tool that the signal ends.
EXIT_BROKEN_PIPE = 141

# Separates DIR and PATTERN from the grep patterns, or from MATCH REPLACEMENT.
SEPARATOR = "--"


DESC = """\
Find files by a fuzzy pattern, and print, open, grep or change them.

Arguments of the commands, DIR and PATTERNs in any order:
{usages}

DIR: the first argument that is a directory, by default the current one.

PATTERN: any number, all must match; case-sensitive only with an uppercase letter:
  abc    Fuzzy match, e.g. 'a/backup'
  /abc   Fuzzy match, file names only
  abc/   Fuzzy match, only directories
  *.py   Glob, matches file names only
  PY     A file class, see below
At least one PATTERN must reach the file name; the others may match directories only.

GREP_PATTERN:
  abc               Lines with abc; * and ? are globs
  ^abc, ~abc, abc~  Lines without abc
  [abc], {abc}      The whole word abc"""


def commands_usage() -> str:
    """
    The table of the commands' arguments; commands with the same arguments share a line.
    """
    names_by_usage: dict[tuple[str, ...], list[str]] = {}
    for name, (command_class, _) in COMMANDS.items():
        names_by_usage.setdefault(tuple(command_class.usage()), []).append(name)

    names = {usage: ", ".join(names) for usage, names in names_by_usage.items()}
    width = max(len(n) for n in names.values())
    return "\n".join(
        f"  {names[usage] if i == 0 else '':{width}}  {form}"
            for usage in names_by_usage
                for i, form in enumerate(usage)
    )


def build_argument_parser() -> ap.ArgumentParser:
    # Names of one class share its regex: PY|PYTHON.
    class_names: dict[int, list[str]] = {}
    for name, regex in FILE_CLASSES.items():
        class_names.setdefault(id(regex), []).append(name)
    file_classes = ", ".join("|".join(names) for names in class_names.values())

    epilog = f"""\
File classes: {file_classes}, {GIT_FILE_CLASS}
  {GIT_FILE_CLASS} is the files that git status lists in DIR: added, modified, renamed,
  untracked. Only as PATTERN, e.g. `vf GIT`, `grepf TODO GIT`.""" + """

Environment:
  ENVI_FFIND_CACHE_DIR           Directory for cached scans; no caching without it
  ENVI_FFIND_CACHE_MIN_ENTRIES   Cache a scan with at least this many entries
  ENVI_FFIND_CACHE_MIN_DURATION  Cache a scan that took at least this many seconds
  ENVI_FFIND_CACHE_MAX_LIFETIME  Use a cached scan for at most this many seconds
  ENVI_FFIND_SKIP_SUBDIRS        Subdirectories not to scan, e.g. .git:__pycache__
  ENVI_FFIND_EXCLUDE_GLOBS       Files to leave out, e.g. *.pyc:*.so
  ENVI_FFIND_DEBUG               1 for --debug"""

    return ap.ArgumentParser(
        program   = PROGRAM,
        desc      = DESC.replace("{usages}", commands_usage()),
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
            ap.OptionDesc("--all",            ap.ArgumentType.Flag,                             desc="Disregard ENVI_FFIND_SKIP_SUBDIRS and ENVI_FFIND_EXCLUDE_GLOBS"),
            ap.OptionDesc("-i,--ignore-case", ap.ArgumentType.Flag,                             desc="Ignore case in grep"),
            ap.OptionDesc("-w,--words",       ap.ArgumentType.Flag,                             desc="Match whole words only in grep"),
            ap.OptionDesc("-n,--max-results", ap.ArgumentType.Integer, default=None,            desc="Limit the number of printed files"),
            ap.OptionDesc("-C,--no-cache",    ap.ArgumentType.Flag,                             desc="Disable cached directory scans"),
            ap.OptionDesc("-x,--invalidate",  ap.ArgumentType.Flag,                             desc="Invalidate cached directory scan"),
            ap.OptionDesc("--cache-info",     ap.ArgumentType.Flag,                             desc="Print the cache directory, and the number and size of cached scans"),
            ap.OptionDesc("--clear-cache",    ap.ArgumentType.Flag,                             desc="Remove all cached directory scans"),
            ap.OptionDesc("--color",          ap.ArgumentType.Select({"auto": "auto", "never": "never", "always": "always"}),
                                                                               default="auto",  desc="Colorize the output"),
            ap.OptionDesc("-D,--debug",       ap.ArgumentType.Flag,                             desc="Print debug information about each search"),
        ],
    )


def format_size(size: int) -> str:
    """
    A size in bytes for people: 512 B, 1.5 KiB, 11.2 MiB.
    """
    value = float(size)
    for unit in ("B", "KiB", "MiB", "GiB"):
        if value < 1024 or unit == "GiB":
            return f"{size} B" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024

    raise AssertionError("unreachable")


def run_cache_action(config: Config, clear: bool) -> None:
    """
    --cache-info, or --clear-cache.
    """
    scan_cache = config.scan_cache()
    if scan_cache is None:
        raise FuzzyFindError("Caching is off: ENVI_FFIND_CACHE_DIR is not set")

    if clear:
        count = scan_cache.clear()
        print(f"Removed {count} cached scan{'' if count == 1 else 's'} from {scan_cache.cache_dir_path}")
    else:
        count, size = scan_cache.info()
        print(f"Cache directory: {scan_cache.cache_dir_path}")
        print(f"Cached scans:    {count}, {format_size(size)}")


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
        config = Config(args=args)
        debug.set_enabled(config.debug)

        if args.cache_info or args.clear_cache:
            run_cache_action(config=config, clear=args.clear_cache)
            return 0

        command = command_class(config=config, args=args, words=args.arg or [], after_separator=after_separator)
        command.execute()

        # Inside the try: a reader that quit early is only noticed when the output is flushed.
        sys.stdout.flush()
    except FuzzyFindArgumentError as e:
        print(f"{PROGRAM}: {e}", file=sys.stderr)
        for i, form in enumerate(command_class.usage()):
            print(f"{'Arguments:' if i == 0 else '':10} {form}", file=sys.stderr)
        print(f"Try '{PROGRAM} --help'.", file=sys.stderr)
        return EXIT_USAGE
    except BrokenPipeError:
        # The reader quit early, e.g. `ff | head`: end quietly, as other tools do. stdout goes to /dev/null, so
        # that Python's flush at exit doesn't fail again.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return EXIT_BROKEN_PIPE
    except (FuzzyFindError, OSError) as e:
        print(f"{PROGRAM}: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print()
        return 130

    return 0
