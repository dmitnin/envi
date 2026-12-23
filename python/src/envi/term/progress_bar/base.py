from abc import ABC, abstractmethod


class ProgressBar(ABC):
    """
    Progress of count out of total, rendered in length columns.
    """

    def __init__(self, length: int, total: int = 0, count: int = 0):
        self._length = length
        self._total = total
        self._count = count

        if self._length < 1:
            raise ValueError(f"Cannot create {type(self).__name__} with length={self._length}")

    @property
    def length(self) -> int:
        return self._length

    @property
    def total(self) -> int:
        return self._total

    @property
    def count(self) -> int:
        return self._count

    @property
    def progress(self) -> float:
        """
        From 0.0 to 1.0; 0.0 while the total is 0.
        """
        if self._total <= 0:
            return 0.0

        return min(1.0, self._count / self._total)

    def update(self,
               total: int | None = None,
               total_inc: int | None = None,
               count: int | None = None,
               count_inc: int | None = None) -> None:
        if total is not None:
            self._total = total
        elif total_inc is not None:
            self._total += total_inc

        if count is not None:
            self._count = count
        elif count_inc is not None:
            self._count += count_inc

    @abstractmethod
    def render(self) -> str:
        """
        Exactly length columns.
        """

    def _str_percents(self) -> str:
        return str(int(100.0 * self.progress + 0.5)) + "%"

    def _str_count_total(self) -> str:
        return f"{self._count}/{self._total}"

    def _str_count(self) -> str:
        if len(result := str(self._count)) <= self._length:
            return result
        elif len(result := str(int(self._count / 1000 + 0.5)) + "K") <= self._length:
            return result
        elif len(result := str(int(self._count / 1000000 + 0.5)) + "M") <= self._length:
            return result
        else:
            return str(self._count)[0]
