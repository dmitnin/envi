from envi.app.dude.command.command import Command
from envi.args.argument_parser import EXIT_USAGE

import sys
from dataclasses import dataclass


_HELP_OPTIONS = ("-h", "--help")


@dataclass(frozen=True)
class CommandGroup:
    """
    Commands and groups under one name: dude NAME CHILD [ARGS...].
    dude itself is the root group.
    """

    name:     str
    desc:     str
    children: list["CommandGroup | Command"]

    def find(self, name: str) -> "CommandGroup | Command | None":
        return next((child for child in self.children if child.name == name), None)

    def help(self, program: str) -> str:
        """
        The help text, ending with a newline.
        """
        width = max(len(child.name) for child in self.children)
        lines = [
            f"Usage: {program} COMMAND [ARGS...]",
            "",
            f"{self.desc}.",
            "",
            "Commands:",
            *(f"  {child.name:<{width}}  {child.desc}" for child in self.children),
            "",
            f"Run '{program} COMMAND --help' for a command's help.",
        ]
        return "\n".join(lines) + "\n"

    def run(self, program: str, argv: list[str]) -> int:
        """
        Run the child that argv names; program is e.g. "dude GROUP".
        """
        if not argv:
            print(self.help(program), end="", file=sys.stderr)
            return EXIT_USAGE

        if argv[0] in _HELP_OPTIONS:
            print(self.help(program), end="")
            return 0

        name, *rest = argv

        child = self.find(name)
        if child is None:
            print(f"{program}: Unknown command {name!r}", file=sys.stderr)
            print(f"Try '{program} --help'.", file=sys.stderr)
            return EXIT_USAGE

        return child.run(f"{program} {child.name}", rest)

    def complete(self, program: str, words: list[str]) -> list[str]:
        """
        Completions for the last of words, as envi.args.ArgumentParser.complete()
        gives them: the children's names, then a child's own completions.
        """
        if not words:
            return []

        if len(words) == 1:
            prefix = words[0]
            if prefix.startswith("-"):
                return [name for name in reversed(_HELP_OPTIONS) if name.startswith(prefix)][:1]

            return [f"{child.name}\t{child.desc}" for child in self.children if child.name.startswith(prefix)]

        child = self.find(words[0])
        if child is None:
            return []

        return child.complete(f"{program} {child.name}", words[1:])
