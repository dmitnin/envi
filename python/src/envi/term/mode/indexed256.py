from envi.term.color import TermColor, TermColorLayer
from envi.type.color import Color


Code = int


class TermModeIndexed256:
    """
    Extended 256-color mode (8-bit), ESC[38;5;<code>m and ESC[48;5;<code>m.

    The codes:
    - 0..7: standard colors (black, red, green, yellow, blue, magenta, cyan,
      white), 8..15: their bright versions. Their actual colors depend on the
      terminal's theme.
    - 16..231: a 6×6×6 color cube, code = 16 + 36⋅r + 6⋅g + b, where r, g and b
      are levels from 0 to 5.
    - 232..255: 24 shades of gray from dark to light, without pure black and
      pure white, which this class takes from codes 0 and 15.
    """

    COLOR_SIZE     = 6   # Levels per channel in the color cube
    GRAYSCALE_SIZE = 26  # Black, 24 grays, white

    @classmethod
    def of_code(cls, code: Code, layer: TermColorLayer) -> TermColor:
        match layer:
            case TermColorLayer.FOREGROUND:
                return TermColor(f"\033[38;5;{code}m")
            case TermColorLayer.BACKGROUND:
                return TermColor(f"\033[48;5;{code}m")
            case _:
                raise ValueError(f"Unknown layer={layer!r}")

    @classmethod
    def of_color(cls, color: Color, layer: TermColorLayer) -> TermColor:
        if color.is_grayscale():
            return cls.of_grayscale(
                luminance = color.scaled_luminance(cls.GRAYSCALE_SIZE),
                layer     = layer,
            )
        return cls.of_rgb(
            red   = color.scaled_red(cls.COLOR_SIZE),
            green = color.scaled_green(cls.COLOR_SIZE),
            blue  = color.scaled_blue(cls.COLOR_SIZE),
            layer = layer,
        )

    @classmethod
    def of_grayscale(cls, luminance: int, layer: TermColorLayer) -> TermColor:
        assert 0 <= luminance < cls.GRAYSCALE_SIZE

        if luminance == 0:
            code = 0                       # Black
        elif luminance == cls.GRAYSCALE_SIZE - 1:
            code = 15                      # Bright white
        else:
            code = 232 + (luminance - 1)   # Grays

        return cls.of_code(code=code, layer=layer)

    @classmethod
    def of_rgb(cls, red: int, green: int, blue: int, layer: TermColorLayer) -> TermColor:
        assert 0 <= red   < cls.COLOR_SIZE
        assert 0 <= green < cls.COLOR_SIZE
        assert 0 <= blue  < cls.COLOR_SIZE

        return cls.of_code(
            code  = 16 + 36 * red + 6 * green + blue,
            layer = layer,
        )
