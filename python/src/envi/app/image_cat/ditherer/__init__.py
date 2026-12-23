from envi.app.image_cat.ditherer.ditherer_1x1 import Ditherer1x1
from envi.app.image_cat.ditherer.ditherer_2x2 import Ditherer2x2
from envi.app.image_cat.ditherer.ditherer_4x4 import Ditherer4x4
from envi.app.image_cat.ditherer.ditherer_random import DithererRandom

from enum import Enum


class Ditherer(Enum):
    CHECK_1X1 = Ditherer1x1
    CHECK_2X2 = Ditherer2x2
    CHECK_4X4 = Ditherer4x4
    RANDOM    = DithererRandom
