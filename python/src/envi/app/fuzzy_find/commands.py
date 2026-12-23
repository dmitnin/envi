from envi.app.fuzzy_find.command.base import Command
from envi.app.fuzzy_find.command.find import CommandFind
from envi.app.fuzzy_find.command.grep import CommandGrep
from envi.app.fuzzy_find.command.grep_vim import CommandGrepVim
from envi.app.fuzzy_find.command.replace import CommandReplace
from envi.app.fuzzy_find.command.touch import CommandTouch
from envi.app.fuzzy_find.command.vim import CommandVim


# Name: (class, description), for -c/--command.
COMMANDS: dict[str, tuple[type[Command], str]] = {
    "find":    (CommandFind,    "Print the found files"),
    "vim":     (CommandVim,     "Open a found file in vim"),
    "touch":   (CommandTouch,   "Create a file in the directory of a found file"),
    "grep":    (CommandGrep,    "Print the lines of the found files that match"),
    "grepvim": (CommandGrepVim, "Open a found file in vim at a matching line"),
    "replace": (CommandReplace, "Replace a string in the found files"),
}
