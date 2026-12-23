from envi.app.dude.command.handler.base import CommandHandler
from envi.app.image_cat.ansi_palette import ANSI_PALETTE
from envi.term.color import TermColor, TermColorLayer
from envi.term.colors import RESET
from envi.term.mode.ansi import TermModeAnsi
from envi.term.mode.truecolor import TermModeTruecolor
from envi.type.color import Color
from envi.type.color_palette import ColorDistance
import envi.args as ap

from types import SimpleNamespace
from typing import override


# Shades of red, green and blue, then a few mixed colors.
_DEFAULT_COLORS = [
    "#ff0000", "#c00000", "#800000", "#400000",
    "#00ff00", "#00c000", "#008000", "#004000",
    "#0000ff", "#0000c0", "#000080", "#000040",
    "#f24fd7", "#f9ff6d", "#f3b97f", "#15b0d7",
]

_NEAREST_COUNT = 4
_SAMPLE = "████"
_LABEL_WIDTH = 9


class _ArgumentTypeColor(ap.ArgumentType):
    METAVAR = "#RRGGBB"

    @override
    def cast(self, value: str) -> Color:
        return Color.of(value)  # Raises ValueError for a wrong format


def _sample(term_color: TermColor) -> str:
    return f"{term_color}{_SAMPLE}{RESET}"


def _truecolor_sample(color: Color) -> str:
    return _sample(TermModeTruecolor.of_color(color, layer=TermColorLayer.FOREGROUND))


class CommandHandlerTermPalette(CommandHandler):
    @override
    def build_argument_parser(self, program: str, desc: str) -> ap.ArgumentParser:
        return ap.ArgumentParser(
            program   = program,
            desc      = (
                f"{desc}.\n"
                "\n"
                "icat --palette=ansi picks the ANSI colors nearest to an image's colors by\n"
                "the colors it assumes for them. The first two lines show those colors and\n"
                "the terminal's real ones: they should look alike. Then, for each COLOR,\n"
                f"the {_NEAREST_COUNT} nearest ANSI colors by each --distance of icat."
            ),
            arguments = [
                ap.ArgumentDesc(
                    name     = "COLOR",
                    type_    = _ArgumentTypeColor(),
                    default  = None,
                    multiple = True,
                    desc     = "Colors to find the nearest ANSI colors for (default: a few shades)",
                ),
            ],
            options   = [],
        )

    @override
    def run(self, args: SimpleNamespace) -> int:
        colors = args.color if args.color is not None else [Color.of(c) for c in _DEFAULT_COLORS]
        distances = list(ColorDistance)

        print(f"{'Assumed:':<{_LABEL_WIDTH}}" + "".join(_truecolor_sample(c) for c in ANSI_PALETTE))
        print(f"{'Real:':<{_LABEL_WIDTH}}" + "".join(
            _sample(TermModeAnsi.of_index(i, layer=TermColorLayer.FOREGROUND)) for i in range(len(ANSI_PALETTE))
        ))
        print()

        column_width = len(_SAMPLE) * _NEAREST_COUNT
        print((" " * _LABEL_WIDTH + " | ".join(f"{d.name:<{column_width}}" for d in distances)).rstrip())

        for color in colors:
            columns = [
                "".join(
                    _truecolor_sample(ANSI_PALETTE[index])
                        for index, _ in ANSI_PALETTE.find_nearest_indexes(color=color, distance=distance, n=_NEAREST_COUNT)
                )
                    for distance in distances
            ]
            print(_truecolor_sample(color) + " --> " + " | ".join(columns))

        return 0
