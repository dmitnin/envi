from envi.term.colors import CLEAR_FROM_CURSOR_TO_END
from envi.term.label import FitPolicy, Label
from envi.term.progress_bar.ascii import ProgressBarAscii
from envi.term.string_utils import Alignment
from envi.term.utils import get_terminal_column_count

import builtins
from typing import Any


class StatusLine:
    """
    A line at the bottom of the terminal with a message and a progress bar,
    redrawn on update(). Until finish(), print() is replaced so that printed
    lines appear above the status line. Only for a terminal: don't use it when
    stdout is piped.
    """

    def __init__(self, message: str, progress_total: int = 0):
        self._orig_print = builtins.print
        builtins.print = self._print

        self._on_screen = False
        self._rendered_str = ""

        terminal_width = get_terminal_column_count() - 1

        self._progress_bar = ProgressBarAscii(
            total  = progress_total,
            count  = 0,
            length = min(36, terminal_width // 3),
        )

        self._label = Label(
            length     = terminal_width - self._progress_bar.length,
            alignment  = Alignment.LEFT,
            fit_policy = FitPolicy.TRIM_HEAD,
        )

        self.update(message=message, progress_count=0)

    def update(self,
               message: str | None = None,
               progress_total: int | None = None,
               progress_total_inc: int | None = None,
               progress_count: int | None = None,
               progress_count_inc: int | None = None) -> None:
        self._label.update(text=message)

        self._progress_bar.update(
            total     = progress_total,
            total_inc = progress_total_inc,
            count     = progress_count,
            count_inc = progress_count_inc,
        )

        self._rendered_str = self._label.render() + self._progress_bar.render()

        self._clear()
        self._show()

    def finish(self) -> None:
        """
        Remove the line and give print() back.
        """
        self._clear()
        builtins.print = self._orig_print

    def _show(self) -> None:
        self._orig_print(self._rendered_str, end="", flush=True)
        self._on_screen = True

    def _clear(self) -> None:
        if self._on_screen:
            self._orig_print("\r" + CLEAR_FROM_CURSOR_TO_END, end="")
            self._on_screen = False

    def _print(self, *args: Any, **kwargs: Any) -> None:
        self._clear()
        self._orig_print(*args, **kwargs)
        if kwargs.get("end", "\n") == "\n":
            self._show()
