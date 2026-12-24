from envi.app.fuzzy_find.command.scan_pattern.base import ScanPattern
from envi.app.fuzzy_find.command.scan_pattern.fuzzy import ScanPatternFuzzy
from envi.app.fuzzy_find.command.scan_pattern.regex import ScanPatternRegex
from envi.app.fuzzy_find.file_classes import GIT_FILE_CLASS, is_file_class
from envi.app.fuzzy_find.globs import looks_like_glob

import os


class ScanArguments:
    """
    Where a command looks, from its words in any order:
      DIR       at most one: the first word that is an existing directory
      GIT       the files that git status lists, instead of all
      PATTERNs  any number, all must match: globs, file classes and fuzzy patterns
    """

    def __init__(self, words: list[str]):
        self._dir_path: str | None = None
        self._from_git = False
        self._patterns: list[ScanPattern] = []

        for word in words:
            self._add(word)

    @property
    def dir_path(self) -> str | None:
        return self._dir_path

    @property
    def from_git(self) -> bool:
        return self._from_git

    @property
    def patterns(self) -> list[ScanPattern]:
        return self._patterns

    def _add(self, word: str) -> None:
        if self._dir_path is None and word != "" and os.path.isdir(word):
            self._dir_path = word
        elif word == GIT_FILE_CLASS:
            self._from_git = True
        elif looks_like_glob(word) or is_file_class(word):
            self._patterns.append(ScanPatternRegex(word))
        elif word.strip("/") != "":
            self._patterns.append(ScanPatternFuzzy(word))
