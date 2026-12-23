from envi.app.image_cat.ansi_palette import ANSI_PALETTE
from envi.app.image_cat.renderer.colored import RendererColored
from envi.term.color import TermColor, TermColorLayer
from envi.term.mode.ansi import TermModeAnsi
from envi.type.color import Color

from typing import override


class RendererAnsi(RendererColored):
    """
    The 16 ANSI colors. Dithering mixes the two palette colors nearest to a pixel's.
    """

    @override
    def _get_term_color(self, x: int, y: int, layer: TermColorLayer) -> TermColor:
        color = self._get_pixel(x, y)

        if color.is_grayscale():
            return TermModeAnsi.of_grayscale(
                luminance = self.ditherer.dither(x, y, color.luminance() * (TermModeAnsi.GRAYSCALE_SIZE - 1)),
                layer     = layer,
            )

        return TermModeAnsi.of_index(self._pick_nearest_index(x, y, color), layer=layer)

    def _pick_nearest_index(self, x: int, y: int, color: Color) -> int:
        """
        The index in ANSI_PALETTE of one of the two colors nearest to color,
        picked by the ditherer in proportion to how near each is.
        """
        (index1, distance1), (index2, distance2) = ANSI_PALETTE.find_nearest_indexes(
            color    = color,
            distance = self._distance,
            n        = 2,
        )

        if distance1 == 0.0:
            return index1

        return self.ditherer.pick(x, y, index1, index2, p_lo=distance2 / (distance1 + distance2))
