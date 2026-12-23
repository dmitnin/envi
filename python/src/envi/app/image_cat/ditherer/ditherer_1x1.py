from envi.app.image_cat.ditherer.base import DithererBase

from typing import override


class Ditherer1x1(DithererBase):
    """
    No dithering: the nearer value.
    """

    @override
    def pick(self, x: int, y: int, value_lo: int, value_hi: int, p_lo: float) -> int:
        return value_hi if p_lo < 0.5 else value_lo
