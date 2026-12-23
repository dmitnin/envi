from envi.app.image_cat.ditherer.base import DithererBase

import random
from typing import override


class DithererRandom(DithererBase):
    """
    value_lo with probability p_lo.
    """

    @override
    def pick(self, x: int, y: int, value_lo: int, value_hi: int, p_lo: float) -> int:
        return value_lo if random.random() < p_lo else value_hi
