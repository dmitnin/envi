from envi.app.dude.command.handler.base import CommandHandler
from envi.app.symbols.ascii_art import ASCII_ARTS, AsciiArt, find_ascii_arts
import envi.args as ap

import sys
from types import SimpleNamespace
from typing import override


def format_ascii_art(art: AsciiArt) -> str:
    """
    The name, then the art on lines of its own, easy to select.
    """
    return f"{art.name}:\n" + art.text.strip("\n")


class CommandHandlerAscii(CommandHandler):
    @override
    def build_argument_parser(self, program: str, desc: str) -> ap.ArgumentParser:
        return ap.ArgumentParser(
            program   = program,
            desc      = (
                f"{desc}.\n"
                "\n"
                "Without a KEYWORD, print all of it. Otherwise find the art whose name or\n"
                "keywords have words that start with each KEYWORD."
            ),
            arguments = [
                ap.ArgumentDesc(
                    name     = "KEYWORD",
                    type_    = ap.ArgumentType.String,
                    default  = None,
                    multiple = True,
                    desc     = "Words to find art by, e.g. hug",
                ),
            ],
            options   = [],
        )

    @override
    def run(self, args: SimpleNamespace) -> int:
        found = find_ascii_arts(args.keyword) if args.keyword else ASCII_ARTS
        if not found:
            print("Nothing found", file=sys.stderr)
            return 1

        print("\n\n".join(format_ascii_art(art) for art in found))
        return 0
