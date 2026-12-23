"""
icat: show an image in the terminal, in colored half-block characters.

Several renderings of one image can be shown side by side, for comparing
palettes and dithering, with --preset.
"""

from envi.app.image_cat.ditherer import Ditherer
from envi.app.image_cat.image.base import Image, ImageError
from envi.app.image_cat.image_loader import ImageDriver, default_driver, load_image, load_image_and_resize
from envi.app.image_cat.preset import PRESETS, Preset, PresetCell
from envi.app.image_cat.renderer import Renderer
from envi.term.utils import get_terminal_column_count, get_terminal_line_count, is_256_color_supported, is_true_color_supported
from envi.type.color import Color
from envi.type.color_palette import ColorDistance
import envi.args as ap

import os
import sys
from dataclasses import dataclass
from types import SimpleNamespace


PROGRAM = "icat"

DEFAULT_BG_COLOR = Color.of("#ffffff")

SPACING_X    = 2  # Columns between images
SPACING_Y    = 1  # Lines between rows of images
PADDING_VERT = 4  # Lines kept for the header, blank lines and the next prompt


@dataclass(frozen=True)
class RenderedImage:
    scanlines: list[str]
    width:     int  # In characters on screen; scanlines also hold escape sequences

    @classmethod
    def build(cls,
              image: Image,
              renderer: Renderer,
              grayscale: bool,
              bg_color: Color,
              ditherer: Ditherer,
              inverted: bool,
              distance: ColorDistance) -> "RenderedImage":
        renderer_instance = renderer.value(
            image     = image,
            bg_color  = bg_color,
            grayscale = grayscale,
            ditherer  = ditherer.value(),
            inverted  = inverted,
            distance  = distance,
        )
        return cls(scanlines=renderer_instance.render_image(), width=renderer_instance.scanline_length)


def _default_palette() -> str:
    if is_true_color_supported():
        return "truecolor"
    elif is_256_color_supported():
        return "256"
    else:
        return "ansi"


def _presets_help() -> str:
    lines = ["Presets:"]
    for preset in PRESETS:
        lines.append(f"  {preset.name:<8}  {preset.row_count} × {preset.column_count}")
    return "\n".join(lines)


def build_argument_parser() -> ap.ArgumentParser:
    return ap.ArgumentParser(
        program   = PROGRAM,
        desc      = "Show an image in the terminal.",
        epilog    = _presets_help(),
        arguments = [
            ap.ArgumentDesc(
                name  = "FILE_PATH",
                type_ = ap.ArgumentType.File(
                    regex_pattern       = r"(?i)\.(?:bmp|gif|jpe?g|png|tiff?|webp)$",
                    skip_dirs           = {"__pycache__", "node_modules", "venv"},
                    max_scanned_entries = 10000,
                ),
                desc  = "Path to an image file",
            ),
        ],
        options = [
            ap.OptionDesc(
                name    = "-p,--palette",
                type_   = ap.ArgumentType.Select(
                    choices = {
                        "nocolor,no":  (Renderer.BLACK_WHITE, "No colors, block characters only"),
                        "ansi,16":     (Renderer.ANSI,        "Standard ANSI palette"),
                        "indexed,256": (Renderer.INDEXED,     "256-color indexed palette: 6×6×6 RGB or 26 grays"),
                        "truecolor":   (Renderer.TRUECOLOR,   "True color, 8 bits per channel"),
                        "trueansi":    (Renderer.TRUEANSI,    "Standard ANSI palette in true colors"),
                    },
                ),
                default = _default_palette(),
                desc    = "Palette, by default the best the terminal supports",
            ),
            ap.OptionDesc(
                name  = "-gs,--grayscale",
                type_ = ap.ArgumentType.Flag,
                desc  = "Show the image in grays",
            ),
            ap.OptionDesc(
                name  = "-bw,--blackwhite",
                type_ = ap.ArgumentType.Flag,
                desc  = "Show the image in black and white, same as --palette=nocolor",
            ),
            ap.OptionDesc(
                name    = "-d,--dithering",
                type_   = ap.ArgumentType.Select(
                    choices = {
                        "none,1x1": Ditherer.CHECK_1X1,
                        "2x2":      Ditherer.CHECK_2X2,
                        "4x4":      Ditherer.CHECK_4X4,
                        "random":   Ditherer.RANDOM,
                    },
                ),
                default = "none",
                desc    = "Dithering",
            ),
            ap.OptionDesc(
                name    = "-D,--distance",
                type_   = ap.ArgumentType.Select(
                    choices = {
                        "chessboard,cb": (ColorDistance.CHESSBOARD, "max|c₁-c₂| → min"),
                        "taxicab,tc":    (ColorDistance.TAXICAB,    "sum|c₁-c₂| → min"),
                        "euclidean,eu":  (ColorDistance.EUCLIDEAN,  "√sum(c₁-c₂)² → min"),
                        "hsv":           (ColorDistance.HSV,        "Hue-saturation-value distance"),
                    },
                ),
                default = "taxicab",
                desc    = "How the nearest color is found, with --palette=ansi or trueansi",
            ),
            ap.OptionDesc(
                name  = "-i,--inverted",
                type_ = ap.ArgumentType.Flag,
                desc  = "Draw light pixels instead of dark ones, with --palette=nocolor",
            ),
            ap.OptionDesc(
                name    = "--preset",
                type_   = ap.ArgumentType.Select(choices={preset.name: preset for preset in PRESETS}),
                default = None,
                desc    = "Show a table of renderings, see Presets below",
            ),
            ap.OptionDesc(
                name    = "--driver",
                type_   = ap.ArgumentType.Select(choices={driver.value: driver for driver in ImageDriver}),
                default = None,
                desc    = "Library that loads the image, by default the first installed of: "
                          + ", ".join(driver.value for driver in ImageDriver),
            ),
        ],
    )


def _build_preset(args: SimpleNamespace) -> Preset:
    if args.preset is not None:
        return args.preset

    return Preset(
        name = "adhoc",
        rows = ((
            PresetCell(
                renderer = Renderer.BLACK_WHITE if args.blackwhite else args.palette,
                distance = args.distance,
                ditherer = args.dithering,
            ),
        ),),
    )


def render_table(args: SimpleNamespace, preset: Preset, driver: ImageDriver) -> list[list[RenderedImage]]:
    """
    Each cell of the preset, sized so the whole table fits the terminal.
    """
    term_width = get_terminal_column_count()
    term_height = get_terminal_line_count()

    max_width = max(1, (term_width - SPACING_X * (preset.column_count - 1)) // preset.column_count)

    # Two pixels per line, rounded down to whole lines.
    max_height = 2 * ((term_height - PADDING_VERT - SPACING_Y * (preset.row_count - 1)) // preset.row_count)
    max_height = max(2, max_height)

    image = load_image_and_resize(
        file_path  = args.file_path,
        driver     = driver,
        max_width  = max_width,
        max_height = max_height,
    )

    return [
        [
            RenderedImage.build(
                image     = image,
                renderer  = cell.renderer,
                grayscale = args.grayscale,
                bg_color  = DEFAULT_BG_COLOR,
                ditherer  = cell.ditherer,
                inverted  = args.inverted,
                distance  = cell.distance,
            )
                for cell in row
        ]
            for row in preset.rows
    ]


def print_table(table: list[list[RenderedImage]]) -> None:
    for row_index, row in enumerate(table):
        if row_index > 0:
            print("\n" * SPACING_Y, end="")

        line_count = max(len(rendered.scanlines) for rendered in row)

        for line in range(line_count):
            parts = [
                rendered.scanlines[line] if line < len(rendered.scanlines) else " " * rendered.width
                    for rendered in row
            ]
            print((" " * SPACING_X).join(parts))


def main(argv: list[str] | None = None) -> int:
    args = build_argument_parser().parse_or_exit(argv)
    preset = _build_preset(args)

    try:
        driver = args.driver or default_driver()
        image = load_image(file_path=args.file_path, driver=driver)
        print(f"Image: {image.width} ⨯ {image.height}, File Size: {os.path.getsize(args.file_path)}")
        table = render_table(args, preset, driver)
    except (ImageError, OSError) as e:
        print(f"{PROGRAM}: {e}", file=sys.stderr)
        return 1

    print()
    print_table(table)
    print()
    return 0
