from envi.app.git_console.file import FileStatus, Status
from envi.term.color import TermColorLayer
from envi.term.colors import BOLD, ITALIC, RESET, STRIKETHROUGH, UNDERLINE
from envi.term.mode.truecolor import TermModeTruecolor


class Color:
    def __init__(self,
                 fg: str | None = None,
                 bg: str | None = None,
                 bold: bool = False,
                 italic: bool = False,
                 underline: bool = False,
                 strikethrough: bool = False):
        """fg and bg are HTML-like colors, '#RRGGBB'."""
        self._value = ""

        if fg is not None:
            self._value += str(TermModeTruecolor.of_color(fg, TermColorLayer.FOREGROUND))
        if bg is not None:
            self._value += str(TermModeTruecolor.of_color(bg, TermColorLayer.BACKGROUND))
        if bold:
            self._value += str(BOLD)
        if italic:
            self._value += str(ITALIC)
        if underline:
            self._value += str(UNDERLINE)
        if strikethrough:
            self._value += str(STRIKETHROUGH)

    def __str__(self) -> str:
        return self._value

    def __call__(self, arg: object) -> str:
        return f"{self}{arg}{RESET}"


class Colors:
    USER_PROMPT            = Color(fg="#ff5f00")
    INTERACTIVE_PROMPT     = Color(fg="#a0a000", bold=True)
    ERROR                  = Color(fg="#ff0000", bold=True)
    SHELL_COMMAND          = Color(fg="#808080", italic=True)
    GIT_LOG_DATE_TIME      = Color(fg="#60c0c0")
    GIT_LOG_COMMIT_HASH    = Color(fg="#b0b0b0")
    GIT_LOG_COMMIT_MESSAGE = Color()

    FILE_STATUS = {
        (Status.UNTRACKED, Status.UNTRACKED): Color(fg="#006600"),
        (Status.NONE,      Status.MODIFIED):  Color(fg="#0000cc"),
        (Status.ADDED,     Status.NONE):      Color(fg="#006600", bold=True),
        (Status.ADDED,     Status.MODIFIED):  Color(fg="#006600", bg="#99cc99", bold=True),
        (Status.MODIFIED,  Status.NONE):      Color(fg="#0000cc", bold=True),
        (Status.MODIFIED,  Status.MODIFIED):  Color(fg="#0000cc", bg="#9999cc", bold=True),
        (Status.RENAMED,   Status.NONE):      Color(fg="#006666", bold=True),
        (Status.RENAMED,   Status.MODIFIED):  Color(fg="#006666", bg="#99cccc", bold=True),
        (Status.DELETED,   Status.NONE):      Color(bold=True, strikethrough=True),
        (Status.NONE,      Status.DELETED):   Color(bold=True, strikethrough=True),
    }

    # Any other status, e.g. a merge conflict
    FILE_STATUS_OTHER = Color(fg="#ff0000")

    OLD_FILE_PATH = Color(fg="#006666")

    HELP_COMMAND     = Color(bold=True)
    HELP_ARGUMENTS   = Color(fg="#000080", bold=True)
    HELP_DESCRIPTION = Color()

    @classmethod
    def file_status(cls, file_status: FileStatus) -> Color:
        return cls.FILE_STATUS.get((file_status.staged, file_status.unstaged), cls.FILE_STATUS_OTHER)
