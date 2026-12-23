from envi.chronometer import Chronometer

from dataclasses import dataclass
from typing import Any


@dataclass
class ChronoStatsRecord:
    what:        str
    chronometer: Chronometer
    extra_info:  Any = None


class ChronoStats:
    """
    Durations of consecutive stages, e.g. "Scan directories: 0.012345s (1234)".
    """

    def __init__(self) -> None:
        self._records: list[ChronoStatsRecord] = []

    def start(self, what: str) -> None:
        if not self._is_last_finished():
            raise RuntimeError("Could not open a new ChronoStats record while the last one is not finished")

        self._records.append(ChronoStatsRecord(what=what, chronometer=Chronometer()))

    def finish(self, extra_info: Any = None) -> None:
        if self._is_last_finished():
            raise RuntimeError("Could not finish ChronoStats record: none is open")

        self._records[-1].chronometer.stop()
        self._records[-1].extra_info = extra_info

    def to_string(self) -> str:
        """
        One line per stage, without a trailing newline; "" without stages.
        """
        if not self._is_last_finished():
            raise RuntimeError("Last record of ChronoStats is not finished")

        if not self._records:
            return ""

        what_max_length = max(len(r.what) for r in self._records) + 1

        lines: list[str] = []
        for record in self._records:
            what_colon = record.what + ":"
            extra_info = f" ({record.extra_info})" if record.extra_info is not None else ""
            lines.append(f"{what_colon:<{what_max_length}} {record.chronometer.duration:.6f}s{extra_info}")

        return "\n".join(lines)

    def _is_last_finished(self) -> bool:
        return not self._records or self._records[-1].chronometer.is_stopped()
