"""
got: an interactive git console. Lists the changed files with numbers, and
runs short commands on them: `a 3` stages file 3, `d` diffs the selected file,
`c Message.` commits. Type `h` for the list of commands.
"""

from envi.app.git_console.colors import Color, Colors
from envi.app.git_console.command.utils import print_error
from envi.app.git_console.commands import COMMANDS
from envi.app.git_console.config import Config
from envi.app.git_console.context import Context
from envi.app.git_console.file import File, Section
from envi.app.git_console.git import Git, GitError
from envi.shell import Shell
from envi.term.colors import BOLD, RESET
from envi.term.utils import readline_prompt

import argparse
import re

try:
    # Importing readline gives input() line editing: arrow keys, history.
    import readline  # noqa: F401  # pyright: ignore[reportUnusedImport]
except ImportError:
    pass


QUIT_COMMANDS = ("q", "quit", "x", "exit")

SECTION_NAMES = {
    Section.UNMERGED:  "Unmerged",
    Section.STAGED:    "Staged",
    Section.UNSTAGED:  "Unstaged",
    Section.UNTRACKED: "Untracked",
}


def print_files_with_numbers(files: list[File], start_no: int, last_file_path: str | None) -> None:
    if not files:
        return

    max_path_len = max(len(file.path) for file in files)

    for file_no, file in enumerate(files, start=start_no):
        color = Colors.file_status(file.status)

        old_file_path = ""
        if file.old_path is not None:
            indent = " " * (max_path_len - len(file.path))
            old_file_path = f"{indent}{Colors.OLD_FILE_PATH} ← {file.old_path}{RESET}"

        if file.path == last_file_path:
            color_file_no = Color(bold=True)
            file_no_text = f"▶ {file_no}."
        else:
            color_file_no = Color()
            file_no_text = f"{file_no}."

        print(f"{color_file_no}{file_no_text:>6}{RESET} {color}[{file.status}] {file.path}{RESET}{old_file_path}")


def print_context(context: Context) -> None:
    start_no = 1
    for section, section_name in SECTION_NAMES.items():
        section_files = context.files_filtered_by(section=section)
        if section_files:
            print(f"{section_name}:")
            print_files_with_numbers(section_files, start_no, context.last_file_path)
            start_no += len(section_files)


def unpushed_commit_count() -> str:
    """For the prompt: '', ' 3' or ' 9+'."""
    max_n = Config.MAX_UNPUSHED_COMMITS_SHOWN
    count = len(Git.unpushed_commit_hashes(max_n=max_n + 1))
    if count == 0:
        return ""
    if count <= max_n:
        return f" {count}"
    return f" {max_n}+"


def make_prompt() -> str:
    branch = f" {Git.current_branch()}" if Config.PROMPT_SHOW_CURRENT_BRANCH else ""
    unpushed = unpushed_commit_count()
    # Bold while there are unpushed commits.
    return f"{BOLD if unpushed else ''}{Colors.USER_PROMPT}git{branch}{unpushed}> "


def execute_command(user_input: str, context: Context) -> bool:
    """Run one command line; return True if the file list should be refreshed."""
    if match := re.search(r"^(\d+)$", user_input):
        command_name, arg_line = "select", match.group(1)
    elif match := re.search(r"^([A-Za-z]+)(?:\s+(\S.*))?$", user_input):
        command_name, arg_line = match.group(1), match.group(2)
    elif match := re.search(r"^([A-Za-z]+)(\d+)$", user_input):  # e.g. `a3`
        command_name, arg_line = match.group(1), match.group(2)
    else:
        print_error(f"Invalid command line '{user_input}'")
        return False

    command = COMMANDS.get(command_name)
    if command is None:
        print_error(f"Unknown command '{command_name}', type h for help")
        return False
    return command.execute(arg_line=arg_line, context=context)


def main(argv: list[str] | None = None) -> int:
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args(argv)

    try:
        project_dir_path = Git.project_dir_path()
    except GitError as e:
        print_error(str(e))
        return 1

    print(f"Project dir: {project_dir_path}")
    print()

    context = Context()
    update_context = True

    while True:
        if update_context:
            context.update()
            print_context(context)
            print()

        try:
            user_input = input(readline_prompt(make_prompt())).strip()
            print(RESET, end="")
        except EOFError:
            print(RESET)
            print()
            break
        except KeyboardInterrupt:
            # Like a shell: drop the line, ask again.
            print(RESET)
            update_context = False
            continue

        if user_input.lower() in QUIT_COMMANDS:
            print()
            break

        if user_input == "":
            if not context.is_empty():
                print()
            update_context = True
            continue

        print()
        try:
            update_context = execute_command(user_input, context)
        except KeyboardInterrupt:
            print(RESET)
            print_error("Interrupted")
            update_context = True
        print()

    Shell.execute("git status")
    return 0
