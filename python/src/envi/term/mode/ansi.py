from envi.term.color import TermColor, TermColorLayer


Code = int


class TermModeAnsi:
    """
    Standard ANSI 16-color mode. The colors the codes show depend on the
    terminal's palette, so there's no mapping from a Color here.
    """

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
    def of_grayscale(cls, luminance: int, layer: TermColorLayer) -> TermColor:
        assert 0 <= luminance < cls.GRAYSCALE_SIZE

        return cls.of_code(
            code = cls.GRAYSCALE_CODES[layer][luminance],
        )
