#!/usr/bin/env python3
"""
Walk through the modified files of a git repository one by one: show each
file's diff and choose to stage it, edit it, see the diff again or skip it.

Only tracked files with unstaged changes are listed; deleted files are left
out. The diff ignores whitespace changes and goes through git's pager, so the
pager set in git's config (e.g. diff-highlight) applies.
"""

from envi.term.colors import CLEAR_SCREEN, CLEAR_SCROLLBACK, MOVE_CURSOR_TO_TOP_LEFT

import argparse
import os
import subprocess
import sys

try:
    # Importing readline gives input() line editing: arrow keys, history.
    import readline  # noqa: F401  # pyright: ignore[reportUnusedImport]
except ImportError:
    pass


HELP = "a - add (stage) the file, e - edit, d - show the diff again, s - skip, q - quit"


class GitError(Exception):
    pass


def git(*args: str) -> str:
    result = subprocess.run(["git", *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise GitError(result.stderr.strip() or f"git {args[0]} failed")
    return result.stdout


def modified_files() -> list[str]:
    """Paths relative to the repository root, of tracked files with unstaged changes."""
    output = git("diff", "--name-only", "--diff-filter=d", "-z")
    return [path for path in output.split("\0") if path]


def clear_screen() -> None:
    if sys.stdout.isatty():
        print(MOVE_CURSOR_TO_TOP_LEFT + CLEAR_SCREEN + CLEAR_SCROLLBACK, end="", flush=True)


def show_diff(path: str) -> None:
    clear_screen()
    subprocess.run(["git", "--paginate", "diff", "-w", "--", path])


def edit(path: str) -> None:
    editor = git("var", "GIT_EDITOR").strip()
    # The editor setting may hold arguments, so let the shell split it, as git does.
    subprocess.run(["sh", "-c", f'{editor} "$@"', editor, path])


def stage(path: str) -> None:
    subprocess.run(["git", "add", "--", path])


def review_file(path: str, file_no: int, file_count: int) -> bool:
    """Return False if the user quits."""
    show_diff(path)

    while True:
        try:
            answer = input(f"({file_no}/{file_count}) {path} git> ").strip()
        except EOFError:
            print()
            return False

        match answer:
            case "a":
                stage(path)
                return True
            case "e":
                edit(path)
            case "d":
                show_diff(path)
            case "s":
                return True
            case "q":
                return False
            case _:
                print(HELP)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Review the modified files of a git repository one by one and stage them.",
        epilog=f"Answers at the prompt: {HELP}.",
    )
    parser.parse_args(argv)

    try:
        root = git("rev-parse", "--show-toplevel").strip()
        # Paths from `git diff` are relative to the root, so work from there.
        os.chdir(root)
        paths = modified_files()
    except GitError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    if not paths:
        print("No modified files")
        return 0

    for file_no, path in enumerate(paths, start=1):
        if not review_file(path, file_no, len(paths)):
            break
    return 0


if __name__ == "__main__":
    sys.exit(main())
