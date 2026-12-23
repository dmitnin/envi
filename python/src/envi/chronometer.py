import time


class Chronometer:
    """
    Measures time from its creation to stop(), in seconds of the wall clock.
    """

    def __init__(self) -> None:
        self._ts_started: float = self.now()
        self._ts_stopped: float | None = None

    @property
    def ts_started(self) -> float:
        return self._ts_started

    @property
    def ts_stopped(self) -> float | None:
        return self._ts_stopped

    def is_stopped(self) -> bool:
        return self._ts_stopped is not None

    def stop(self) -> None:
        if self._ts_stopped is not None:
            raise RuntimeError("Chronometer is already stopped")

        self._ts_stopped = self.now()

    @property
    def duration(self) -> float | None:
        """
        Seconds from start to stop, or None while running.
        """
        if self._ts_stopped is None:
            return None

        return self._ts_stopped - self._ts_started

    @classmethod
    def now(cls) -> float:
        return time.time()
