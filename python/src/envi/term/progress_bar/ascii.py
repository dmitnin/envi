from envi.term.progress_bar.base import ProgressBar
from envi.term.string_utils import spaces

from typing import override


class ProgressBarAscii(ProgressBar):
    """
    A bar of block characters, then the percents and count/total, as much as fits.
    """

    BAR_CHAR_FILLED  = "▓"
    BAR_CHAR_EMPTY   = "░"
    SPACING_BAR      = " "
    SPACING_PERCENTS = " "

    MIN_BAR_LENGTH = 2

    def _render_bar(self, bar_length: int) -> str:
        assert bar_length >= self.MIN_BAR_LENGTH

        fill_count = int(bar_length * self.progress + 0.5)
        return self.BAR_CHAR_FILLED * fill_count + self.BAR_CHAR_EMPTY * (bar_length - fill_count)

    def _try_to_fit(self, with_bar: bool, percents: str | None, count_total: str | None) -> str | None:
        if percents is not None:
            result = percents
            if count_total is not None:
                result += self.SPACING_PERCENTS + count_total
        elif count_total is not None:
            result = count_total
        else:
            result = ""

        if with_bar:
            if result:
                result = self.SPACING_BAR + result

            if self.MIN_BAR_LENGTH + len(result) <= self.length:
                return self._render_bar(self.length - len(result)) + result
            return None

        if len(result) <= self.length:
            return spaces(self.length - len(result)) + result
        return None

    @override
    def render(self) -> str:
        # From the most to the least detailed, the first that fits.
        attempts = [
            (True,  self._str_percents(), self._str_count_total()),
            (True,  None,                 self._str_count_total()),
            (True,  None,                 self._str_count()),
            (False, self._str_percents(), self._str_count_total()),
            (False, self._str_percents(), self._str_count()),
            (False, None,                 self._str_count_total()),
            (False, None,                 self._str_count()),
        ]

        for with_bar, percents, count_total in attempts:
            if (result := self._try_to_fit(with_bar, percents, count_total)) is not None:
                return result

        return spaces(self.length)
