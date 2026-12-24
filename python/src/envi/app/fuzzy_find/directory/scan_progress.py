from envi.term.status_line import StatusLine

import time


class DirectoryScanProgress:
    """
    A status line for a directory scan that takes long: shown only after `delay` seconds, and redrawn at most every
    `interval` seconds. The bar is the directories scanned out of those found so far. Only for a terminal, as
    StatusLine.
    """

    def __init__(self, delay: float = 0.5, interval: float = 0.05):
        self._delay = delay
        self._interval = interval
        self._started = time.monotonic()
        self._last_update: float | None = None
        self._status_line: StatusLine | None = None

    def update(self, dir_path: str, scanned_count: int, found_count: int) -> None:
        now = time.monotonic()

        if now - self._started < self._delay:
            return

        if self._last_update is not None and now - self._last_update < self._interval:
            return

        self._last_update = now
        message = f"Scanning {dir_path}"

        if self._status_line is None:
            self._status_line = StatusLine(message=message, progress_total=found_count)

        self._status_line.update(message=message, progress_total=found_count, progress_count=scanned_count)

    def finish(self) -> None:
        """
        Removes the status line, if it was shown.
        """
        if self._status_line is not None:
            self._status_line.finish()
            self._status_line = None
