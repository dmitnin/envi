from envi.app.image_cat.ditherer.base import DithererBase
from envi.app.image_cat.image.base import Image
from envi.type.color import Color
from envi.type.color_palette import ColorDistance

from abc import ABC, abstractmethod


class RendererBase(ABC):
    """
    Renders an image as text, one character per two pixels stacked vertically,
    so a character cell, about twice as tall as wide, shows square pixels.
    """

    def __init__(self,
                 image: Image,
                 bg_color: Color,
                 grayscale: bool,
                 ditherer: DithererBase,
                 inverted: bool,
                 distance: ColorDistance):
        """
        bg_color shows through transparent pixels. inverted applies to the
        black-and-white renderer only, distance to the ones with the ANSI palette.
        """
        self._image     = image
        self._bg_color  = bg_color
        self._grayscale = grayscale
        self._ditherer  = ditherer
        self._inverted  = inverted
        self._distance  = distance

    @property
    def image(self) -> Image:
        return self._image

    @property
    def ditherer(self) -> DithererBase:
        return self._ditherer

    @property
    def scanline_count(self) -> int:
        """
        An odd last row of pixels is dropped.
        """
        return self._image.height // 2

    @property
    def scanline_length(self) -> int:
        """
        In characters on screen.
        """
        return self._image.width

    def render_image(self) -> list[str]:
        return [
            self._render_scanline(row)
                for row in range(self.scanline_count)
        ]

    def _render_scanline(self, row: int) -> str:
        return "".join(
            self._render_scanline_char(row, col)
                for col in range(self.scanline_length)
        )

    @abstractmethod
    def _render_scanline_char(self, row: int, col: int) -> str:
        """
        The character for the pixels (col, 2 * row) and (col, 2 * row + 1).
        """

    def _get_pixel(self, x: int, y: int) -> Color:
        color = self._image.get_pixel(x, y).blend(bg_color=self._bg_color)
        return color.grayscale() if self._grayscale else color
