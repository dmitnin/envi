from envi.app.image_cat.ditherer.base import DithererBase

from typing import override


class Ditherer4x4(DithererBase):
    """
    Patterns with a quarter, a half and three quarters of value_lo: 5 levels.
    """

    @override
    def pick(self, x: int, y: int, value_lo: int, value_hi: int, p_lo: float) -> int:
        if p_lo < 0.125:
            return value_hi
        elif p_lo < 0.375:
            return value_lo if x % 2 == 0 and y % 2 == 0 else value_hi
        elif p_lo < 0.625:
            return value_lo if (x + y) % 2 == 0 else value_hi
        elif p_lo < 0.875:
            return value_lo if x % 2 != 0 or y % 2 != 0 else value_hi
        else:
            return value_lo
