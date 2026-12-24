from envi.app.fuzzy_find.file_path.matcher import FilePathMatcher

from abc import ABC, abstractmethod


class ScanPattern(ABC):
    """
    A PATTERN of a command, parsed from its word: what it matches, and how.
    """

    # Patterns are tried in this order, cheap ones first; a path must match them all.
    MATCH_COST = 0

    def __init__(self, text: str):
        self._text = text

    @property
    def text(self) -> str:
        """
        The pattern without its marks, e.g. "abc" of "/abc".
        """
        return self._text

    @property
    def ignore_case(self) -> bool:
        """
        Smart case: a pattern with an uppercase letter is matched case-sensitively.
        """
        return self._text == self._text.lower()

    @property
    def directories_only(self) -> bool:
        return False

    @abstractmethod
    def build_matcher(self) -> FilePathMatcher:
        ...
