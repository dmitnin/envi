from envi.app.fuzzy_find.file_path.matched import MatchedFilePath

from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Any


class FilePathMatcher(ABC):
    @abstractmethod
    def try_match(self, file_path: str) -> MatchedFilePath | None:
        ...

    @abstractmethod
    def sorted_key(self) -> Callable[[MatchedFilePath], Any]:
        ...

    def match(self, file_paths: list[str]) -> list[MatchedFilePath]:
        """
        The paths that match, best first.
        """
        result = []

        for file_path in file_paths:
            matched_file_path = self.try_match(file_path)
            if matched_file_path is not None:
                result.append(matched_file_path)

        return sorted(result, key=self.sorted_key())
