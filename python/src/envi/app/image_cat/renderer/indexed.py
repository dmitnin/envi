from envi.app.image_cat.renderer.colored import RendererColored
from envi.term.color import TermColor, TermColorLayer
from envi.term.mode.indexed256 import TermModeIndexed256

from typing import override


class RendererIndexed(RendererColored):
    """
    The 256-color palette: a 6×6×6 color cube and 26 grays. Dithering works per channel.
    """

    @override
    def _get_term_color(self, x: int, y: int, layer: TermColorLayer) -> TermColor:
        color = self._get_pixel(x, y)

        if color.is_grayscale():
            return TermModeIndexed256.of_grayscale(
                luminance = self.ditherer.dither(x, y, color.luminance() * (TermModeIndexed256.GRAYSCALE_SIZE - 1)),
                layer     = layer,
            )

        def scale_and_dither(channel: float) -> int:
            return self.ditherer.dither(x, y, channel * (TermModeIndexed256.COLOR_SIZE - 1))

        return TermModeIndexed256.of_rgb(
            red   = scale_and_dither(color.red),
            green = scale_and_dither(color.green),
            blue  = scale_and_dither(color.blue),
            layer = layer,
        )
