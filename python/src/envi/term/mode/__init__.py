from envi.term.mode.ansi import TermModeAnsi
from envi.term.mode.indexed256 import TermModeIndexed256
from envi.term.mode.truecolor import TermModeTruecolor
from enum import Enum


class TermMode(Enum):
    ANSI        = TermModeAnsi
    INDEXED_256 = TermModeIndexed256
    TRUE_COLOR  = TermModeTruecolor
