from envi.type.color import Color
from envi.type.color_palette import ColorPalette


# What the 16 ANSI colors look like in GNOME Terminal's default palette, in the
# order of TermModeAnsi.COLOR_CODES. Other terminals show them differently, so
# images rendered with --palette=ansi only look right in a similar palette.
ANSI_PALETTE = ColorPalette(
    colors = [
        Color.of("#171421"),
        Color.of("#c01c28"),
        Color.of("#26a269"),
        Color.of("#a2734c"),
        Color.of("#12488b"),
        Color.of("#a347ba"),
        Color.of("#2aa1b3"),
        Color.of("#d0cfcc"),
        Color.of("#5e5c64"),
        Color.of("#f66151"),
        Color.of("#33da7a"),
        Color.of("#e9ad0c"),
        Color.of("#2a7bde"),
        Color.of("#c061cb"),
        Color.of("#33c7de"),
        Color.of("#ffffff"),
    ],
)
