from envi.app.git_console.colors import Colors
from envi.app.git_console.command.base import Command
from envi.app.git_console.context import Context


COMMAND_HELP: list[tuple[str, str | None, str]] = [
    ("NO",        None,        "Select file by its number"),
    ("a|add",     "[NO]",      "Add file to staged"),
    ("r|reset",   "[NO]",      "Remove file from staged"),
    ("revert",    "[NO]",      "Revert file changes, or a staged rename"),
    ("d",         "[NO]",      "Diff unstaged changes"),
    ("D",         "[NO]",      "Diff staged changes"),
    ("e",         "[NO]",      "Edit file (git's editor)"),
    ("s|skip",    None,        "Unselect the selected file"),
    ("i",         None,        "Go through unstaged files: diff, then add or skip each"),
    ("I",         None,        "Same as i, including untracked files"),
    ("log",       "[N]",       "Print git log (up to N commits)"),
    ("show",      "[N|HASH]",  "Show the N-th last commit (default 1) or a commit by hash"),
    ("c|commit",  "MESSAGE",   "Commit staged changes; the message must end with '.'"),
    ("amend",     "[MESSAGE]", "Amend the last commit, if not pushed: replace its message or edit it"),
    ("push",      None,        "Push changes to origin"),
    ("pull",      None,        "Pull changes from origin"),
    ("h|help",    None,        "Print this help"),
    ("q|quit",    None,        "Quit (also x, exit, Ctrl+D)"),
]


class CommandHelp(Command):
    def execute(self, arg_line: str | None, context: Context) -> bool:
        print("Commands (NO is a file number or path; without it, the selected file):")
        print()
        width = max(len(command) + (len(args) + 1 if args else 0) for command, args, _ in COMMAND_HELP)
        for command, args, description in COMMAND_HELP:
            self._print_command(command, args, description, width)
        print()
        print("An empty line refreshes the file list.")
        return False

    def _print_command(self, command: str, args: str | None, description: str, width: int) -> None:
        line = "    " + Colors.HELP_COMMAND(command)
        if args is not None:
            line += " " + Colors.HELP_ARGUMENTS(args)
        line += " " * (width - len(command) - (len(args) + 1 if args else 0))
        line += "  " + Colors.HELP_DESCRIPTION(description)
        print(line)
