from envi.app.fuzzy_find.file_path.matched import MatchedFilePath

from abc import ABC, abstractmethod


class FilePathMatcher(ABC):
    @abstractmethod
    def try_match(self, file_path: str) -> MatchedFilePath | None:
        ...
