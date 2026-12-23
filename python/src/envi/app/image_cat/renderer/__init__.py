from envi.app.image_cat.renderer.ansi import RendererAnsi
from envi.app.image_cat.renderer.black_white import RendererBlackWhite
from envi.app.image_cat.renderer.indexed import RendererIndexed
from envi.app.image_cat.renderer.trueansi import RendererTrueansi
from envi.app.image_cat.renderer.truecolor import RendererTruecolor

from enum import Enum


class Renderer(Enum):
    BLACK_WHITE = RendererBlackWhite
    ANSI        = RendererAnsi
    INDEXED     = RendererIndexed
    TRUECOLOR   = RendererTruecolor
    TRUEANSI    = RendererTrueansi
