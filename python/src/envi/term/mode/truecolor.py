from envi.term.color import TermColor, TermColorLayer
from envi.type.color import Color


class TermModeTruecolor:
    """24-bit color mode, ESC[38;2;<r>;<g>;<b>m and ESC[48;2;<r>;<g>;<b>m."""

    @classmethod
    def of_color(cls, color: str | Color, layer: TermColorLayer = TermColorLayer.FOREGROUND) -> TermColor:
        """color is a Color or an HTML-like '#RRGGBB' string."""
        if isinstance(color, str):
            color = Color.of(color)

        r, g, b = color.scaled_rgb(256)

        match layer:
            case TermColorLayer.FOREGROUND:
                return TermColor(f"\033[38;2;{r};{g};{b}m")
            case TermColorLayer.BACKGROUND:
                return TermColor(f"\033[48;2;{r};{g};{b}m")
            case _:
                raise ValueError(f"Unknown layer={layer!r}")
