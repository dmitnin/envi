from envi.app.image_cat.ditherer.base import DithererBase

from typing import override


class Ditherer2x2(DithererBase):
    """A
    checkerboard for shares around a half: 3 levels.
    """

    @override
    def pick(self, x: int, y: int, value_lo: int, value_hi: int, p_lo: float) -> int:
        if p_lo < 0.25:
            return value_hi
        elif p_lo < 0.75:
            return value_lo if (x + y) % 2 == 0 else value_hi
        else:
            return value_lo
