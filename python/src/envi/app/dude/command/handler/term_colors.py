from envi.app.dude.command.handler.base import CommandHandler
from envi.term.colors import RESET
import envi.args as ap

from collections.abc import Callable
from types import SimpleNamespace
from typing import override


# Per table: how a code 0...255 becomes an escape sequence, and the table's description.
_TABLES: dict[str, tuple[Callable[[int], str], str]] = {
    "ansi":  (lambda code: f"\033[{code}m",       "SGR codes, ESC[Nm: styles and the 16 ANSI colors"),
    "fg256": (lambda code: f"\033[38;5;{code}m",  "256 foreground colors, ESC[38;5;Nm"),
    "bg256": (lambda code: f"\033[48;5;{code}m",  "256 background colors, ESC[48;5;Nm"),
}

_COLUMN_COUNT = 16


class CommandHandlerTermColors(CommandHandler):
    @override
    def build_argument_parser(self, program: str, desc: str) -> ap.ArgumentParser:
        return ap.ArgumentParser(
            program   = program,
            desc      = f"{desc}.",
            arguments = [
                ap.ArgumentDesc(
                    name  = "TABLE",
                    type_ = ap.ArgumentType.Select({
                        name: (name, desc) for name, (_, desc) in _TABLES.items()
                    }),
                    desc  = "What the codes are",
                ),
            ],
            options   = [],
        )

    @override
    def run(self, args: SimpleNamespace) -> int:
        escape, _ = _TABLES[args.table]
        for code in range(256):
            end = "\n" if (code + 1) % _COLUMN_COUNT == 0 else " "
            print(f"{escape(code)}{code:03d}{RESET}", end=end)
        return 0
