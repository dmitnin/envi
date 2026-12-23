from envi.term.color import TermColor, TermColorLayer
from envi.type.color import Color
from envi.type.color_palette import ColorDistance, ColorPalette


Code = int


class TermModeAnsi:
    """Standard ANSI 16-color mode."""

    # The colors the 16 codes show, as in the GNOME terminal's default palette.
    COLOR_PALETTE = ColorPalette(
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

    COLOR_CODES = {
        TermColorLayer.FOREGROUND: (30, 31, 32, 33, 34, 35, 36, 37,  90,  91,  92,  93,  94,  95,  96,  97),
        TermColorLayer.BACKGROUND: (40, 41, 42, 43, 44, 45, 46, 47, 100, 101, 102, 103, 104, 105, 106, 107),
    }

    # Black, bright black (dark gray), white (light gray), bright white.
    GRAYSCALE_CODES = {
        TermColorLayer.FOREGROUND: (30,  90, 37,  97),
        TermColorLayer.BACKGROUND: (40, 100, 47, 107),
    }

    GRAYSCALE_SIZE = 4

    @classmethod
    def of_code(cls, code: Code) -> TermColor:
        """An SGR sequence, ESC[<code>m: a color or a text style such as bold."""
        if code < 0 or code > 255:
            raise ValueError("Color code is out of range, expected from [0...255]")

        return TermColor(f"\033[{code}m")

    @classmethod
    def of_index(cls, index: int, layer: TermColorLayer) -> TermColor:
        return cls.of_code(code=cls.COLOR_CODES[layer][index])

    @classmethod
    def find_nearest_codes(cls, color: Color, layer: TermColorLayer, distance: ColorDistance, n: int = 1) -> list[tuple[Code, float]]:
        indexes = cls.COLOR_PALETTE.find_nearest_indexes(color=color, distance=distance, n=n)

        return [
            (cls.COLOR_CODES[layer][index], index_distance)
                for index, index_distance in indexes
        ]

    @classmethod
    def of_color(cls, color: Color, layer: TermColorLayer, distance: ColorDistance = ColorDistance.TAXICAB) -> TermColor:
        if color.is_grayscale():
            return cls.of_grayscale(
                luminance = color.scaled_luminance(cls.GRAYSCALE_SIZE),
                layer     = layer,
            )
        return cls.of_code(
            code = cls.find_nearest_codes(color=color, layer=layer, distance=distance, n=1)[0][0],
        )

    @classmethod
    def of_grayscale(cls, luminance: int, layer: TermColorLayer) -> TermColor:
        assert 0 <= luminance < cls.GRAYSCALE_SIZE

        return cls.of_code(
            code  = cls.GRAYSCALE_CODES[layer][luminance],
        )
