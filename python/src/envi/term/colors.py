from envi.term.color import TermColor
from envi.term.mode.ansi import TermModeAnsi
from envi.term.mode.truecolor import TermModeTruecolor


RESET             = TermModeAnsi.of_code(0)
BOLD              = TermModeAnsi.of_code(1)
DIM               = TermModeAnsi.of_code(2)
ITALIC            = TermModeAnsi.of_code(3)
UNDERLINE         = TermModeAnsi.of_code(4)
BLINK_SLOW        = TermModeAnsi.of_code(5)
BLINK_RAPID       = TermModeAnsi.of_code(6)
REVERSE           = TermModeAnsi.of_code(7)
CONCEAL           = TermModeAnsi.of_code(8)
STRIKETHROUGH     = TermModeAnsi.of_code(9)

BLACK             = TermModeAnsi.of_code(30)
RED               = TermModeAnsi.of_code(31)
GREEN             = TermModeAnsi.of_code(32)
YELLOW            = TermModeAnsi.of_code(33)
BLUE              = TermModeAnsi.of_code(34)
MAGENTA           = TermModeAnsi.of_code(35)
CYAN              = TermModeAnsi.of_code(36)
WHITE             = TermModeAnsi.of_code(37)

BG_BLACK          = TermModeAnsi.of_code(40)
BG_RED            = TermModeAnsi.of_code(41)
BG_GREEN          = TermModeAnsi.of_code(42)
BG_YELLOW         = TermModeAnsi.of_code(43)
BG_BLUE           = TermModeAnsi.of_code(44)
BG_MAGENTA        = TermModeAnsi.of_code(45)
BG_CYAN           = TermModeAnsi.of_code(46)
BG_WHITE          = TermModeAnsi.of_code(47)

BRIGHT_BLACK      = TermModeAnsi.of_code(90)
BRIGHT_RED        = TermModeAnsi.of_code(91)
BRIGHT_GREEN      = TermModeAnsi.of_code(92)
BRIGHT_YELLOW     = TermModeAnsi.of_code(93)
BRIGHT_BLUE       = TermModeAnsi.of_code(94)
BRIGHT_MAGENTA    = TermModeAnsi.of_code(95)
BRIGHT_CYAN       = TermModeAnsi.of_code(96)
BRIGHT_WHITE      = TermModeAnsi.of_code(97)

BG_BRIGHT_BLACK   = TermModeAnsi.of_code(100)
BG_BRIGHT_RED     = TermModeAnsi.of_code(101)
BG_BRIGHT_GREEN   = TermModeAnsi.of_code(102)
BG_BRIGHT_YELLOW  = TermModeAnsi.of_code(103)
BG_BRIGHT_BLUE    = TermModeAnsi.of_code(104)
BG_BRIGHT_MAGENTA = TermModeAnsi.of_code(105)
BG_BRIGHT_CYAN    = TermModeAnsi.of_code(106)
BG_BRIGHT_WHITE   = TermModeAnsi.of_code(107)

# Screen Control #

CLEAR_SCREEN               = "\033[2J"
CLEAR_FROM_CURSOR_TO_END   = "\033[K"
CLEAR_FROM_CURSOR_TO_START = "\033[1K"
CLEAR_ENTIRE_LINE          = "\033[2K"
MOVE_CURSOR_TO_TOP_LEFT    = "\033[H"
CLEAR_SCROLLBACK           = "\033[3J"


def term_color(value: str) -> TermColor:
    return TermModeTruecolor.of(value=value)
