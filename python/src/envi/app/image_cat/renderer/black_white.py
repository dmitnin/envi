from envi.app.image_cat.renderer.base import RendererBase

from typing import override


class RendererBlackWhite(RendererBase):
    """
    No colors: block characters in the terminal's text color stand for dark pixels (light ones if inverted).
    """

    @override
    def _render_scanline_char(self, row: int, col: int) -> str:
        level_top    = self._get_level(col, 2 * row)
        level_bottom = self._get_level(col, 2 * row + 1)

        index = 2 * level_top + level_bottom

        if self._inverted:
            return (" ", "▄", "▀", "█")[index]
        else:
            return ("█", "▀", "▄", " ")[index]

    def _get_level(self, x: int, y: int) -> int:
        """
        0 for a dark pixel, 1 for a light one.
        """
        return self.ditherer.dither(x, y, self._get_pixel(x, y).luminance())
