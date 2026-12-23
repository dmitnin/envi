from envi.app.image_cat.renderer.colored import RendererColored
from envi.term.color import TermColor, TermColorLayer
from envi.term.mode.truecolor import TermModeTruecolor

from typing import override


class RendererTruecolor(RendererColored):
    """
    24-bit colors, as they are. Dithering has nothing to do.
    """

    @override
    def _get_term_color(self, x: int, y: int, layer: TermColorLayer) -> TermColor:
        return TermModeTruecolor.of_color(self._get_pixel(x, y), layer=layer)
