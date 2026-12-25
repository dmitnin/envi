from envi.app.dude.command.handler.base import CommandHandler
from envi.app.symbols.unicode_symbols import UNICODE_SYMBOLS, UnicodeSymbol, find_unicode_symbols
import envi.args as ap

import sys
import unicodedata
from types import SimpleNamespace
from typing import override


_MAX_FOUND = 20


def _format(symbol: UnicodeSymbol) -> str:
    # A combining character is drawn over the one before it: give it a dotted circle.
    if unicodedata.category(symbol.char).startswith("M"):
        char = "◌" + symbol.char
    else:
        char = symbol.char

    if unicodedata.east_asian_width(symbol.char) in ("W", "F"):
        padding = "  "
    else:
        padding = "   "

    return f"{char}{padding}{symbol.code:<8}  {symbol.name}"


class CommandHandlerUnicode(CommandHandler):
    @override
    def build_argument_parser(self, program: str, desc: str) -> ap.ArgumentParser:
        return ap.ArgumentParser(
            program   = program,
            desc      = (
                f"{desc}.\n"
                "\n"
                "Without a KEYWORD, print the favorite symbols. Otherwise find the symbols whose\n"
                "names have words that start with each KEYWORD, the favorites first."
            ),
            arguments = [
                ap.ArgumentDesc(
                    name     = "KEYWORD",
                    type_    = ap.ArgumentType.String,
                    default  = None,
                    multiple = True,
                    desc     = "Words to find symbols by, e.g. arrow right",
                ),
            ],
            options   = [
                ap.OptionDesc(
                    name  = "-a,--all",
                    type_ = ap.ArgumentType.Flag,
                    desc  = f"Print all the symbols found, not only the first {_MAX_FOUND}",
                ),
            ],
        )

    @override
    def run(self, args: SimpleNamespace) -> int:
        if not args.keyword:
            for i, (category, symbols) in enumerate(UNICODE_SYMBOLS.items()):
                print(("\n" if i > 0 else "") + f"{category}:")
                for symbol in symbols:
                    print(_format(symbol))
            return 0

        found = find_unicode_symbols(args.keyword)
        if not found:
            print("Nothing found", file=sys.stderr)
            return 1

        shown = found if args.all else found[:_MAX_FOUND]
        for symbol in shown:
            print(_format(symbol))
        if len(shown) < len(found):
            print(f"... and {len(found) - len(shown)} more, see --all", file=sys.stderr)

        return 0
