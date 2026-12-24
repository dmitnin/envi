#!/usr/bin/env python3
"""
Check that `// clang-format off` and `// clang-format on` comments in C/C++
source files come in pairs: every `off` is closed by an `on`, with no `off`
twice in a row and no `on` without an `off` before it.

Scans a directory recursively, or checks a single file. Exits with 1 if any
file has an error.
"""

import argparse
import os
import re
import sys
from collections.abc import Iterable


CPP_SOURCE_FILE_RE = re.compile(r"\.(?:c|cc|cpp|h|hpp|ipp|tcc)$")
CLANG_FORMAT_ANY_RE = re.compile(r"//\s*clang-format")
CLANG_FORMAT_DIRECTIVE_RE = re.compile(r"^\s*//\s*clang-format\s+(\S.*)$")


class DirectiveError(Exception):
    pass


def n_of(count: int, noun: str) -> str:
    return f"{count} {noun}{'' if count == 1 else 's'}"


def check_lines(lines: Iterable[str], file_path: str) -> None:
    """Raise DirectiveError at the first misplaced clang-format directive."""
    last_command = "on"
    last_line_no = 0

    for line_no, line in enumerate(lines, start=1):
        if not CLANG_FORMAT_ANY_RE.search(line):
            continue

        match = CLANG_FORMAT_DIRECTIVE_RE.match(line)
        if not match:
            raise DirectiveError(f"File {file_path}:{line_no} - Malformed clang-format directive")

        command = match.group(1).rstrip()
        if command not in ("on", "off"):
            raise DirectiveError(f"File {file_path}:{line_no} - Unknown clang-format command '{command}'")
        if command == last_command:
            raise DirectiveError(f"File {file_path}:{line_no} - Unexpected clang-format directive")

        last_command = command
        last_line_no = line_no

    if last_command != "on":
        raise DirectiveError(f"File {file_path}:{last_line_no} - Unclosed `clang-format off` directive")


def check_file(file_path: str) -> None:
    try:
        with open(file_path, encoding="utf-8") as file:
            check_lines(file, file_path)
    except (OSError, UnicodeDecodeError) as e:
        raise DirectiveError(f"File {file_path} - Can't read: {e}") from e


def find_source_files(path: str) -> list[str]:
    if os.path.isfile(path):
        return [path]

    file_paths: list[str] = []
    for dir_path, _, file_names in os.walk(path):
        for file_name in file_names:
            if CPP_SOURCE_FILE_RE.search(file_name):
                file_paths.append(os.path.join(dir_path, file_name))
    return sorted(file_paths)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check paired clang-format on/off directives in C/C++ source files.",
    )
    parser.add_argument(
        "path",
        nargs   = "?",
        default = ".",
        help    = "file to check or directory to scan recursively (default: current directory)",
    )
    args = parser.parse_args(argv)

    file_paths = find_source_files(args.path)
    error_count = 0
    for file_path in file_paths:
        try:
            check_file(file_path)
        except DirectiveError as e:
            print(e, file=sys.stderr)
            error_count += 1

    print(f"Checked {n_of(len(file_paths), 'file')}: {n_of(error_count, 'error')}")
    return 1 if error_count else 0


if __name__ == "__main__":
    sys.exit(main())
