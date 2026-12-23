from envi.app.image_cat.renderer.base import RendererBase
from envi.term.color import TermColor, TermColorLayer
from envi.term.colors import RESET

from abc import abstractmethod
from typing import override


class RendererColored(RendererBase):
    """
    Draws "▄": the background color shows the upper pixel, the foreground color the lower one.
    """

    @override
    def _render_scanline_char(self, row: int, col: int) -> str:
        bg = self._get_term_color(x=col, y=2 * row,     layer=TermColorLayer.BACKGROUND)
        fg = self._get_term_color(x=col, y=2 * row + 1, layer=TermColorLayer.FOREGROUND)

        return f"{bg}{fg}▄{RESET}"

    @abstractmethod
    def _get_term_color(self, x: int, y: int, layer: TermColorLayer) -> TermColor:
        ...
