from envi.app.image_cat.ansi_palette import ANSI_PALETTE
from envi.app.image_cat.renderer.ansi import RendererAnsi
from envi.term.color import TermColor, TermColorLayer
from envi.term.mode.truecolor import TermModeTruecolor

from typing import override


class RendererTrueansi(RendererAnsi):
    """
    The colors of ANSI_PALETTE, sent as true colors: shows what --palette=ansi
    looks like in GNOME Terminal, in any true-color terminal.
    """

    @override
    def _get_term_color(self, x: int, y: int, layer: TermColorLayer) -> TermColor:
        index = self._pick_nearest_index(x, y, self._get_pixel(x, y))
        return TermModeTruecolor.of_color(ANSI_PALETTE[index], layer=layer)
