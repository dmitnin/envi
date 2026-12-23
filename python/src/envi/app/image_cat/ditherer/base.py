import math
from abc import ABC, abstractmethod


class DithererBase(ABC):
    """
    Turns an in-between value into one of its two neighbors, so that over an
    area the neighbors mix in the right proportion.
    """

    def dither(self, x: int, y: int, value: float) -> int:
        """
        floor(value) or the next integer, for the pixel at (x, y).
        """
        value_lo = math.floor(value)
        p_lo = 1.0 - (value - value_lo)
        return self.pick(x, y, value_lo, value_lo + 1, p_lo)

    @abstractmethod
    def pick(self, x: int, y: int, value_lo: int, value_hi: int, p_lo: float) -> int:
        """
        value_lo or value_hi for the pixel at (x, y), where p_lo is the share value_lo should get.
        """
