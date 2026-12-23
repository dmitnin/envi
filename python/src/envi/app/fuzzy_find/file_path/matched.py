from envi.app.fuzzy_find.algorithm import Subsequence


class MatchedFilePath:
    """
    A path that matched a pattern, with the indexes of the matched characters.
    """

    def __init__(self, file_path: str, component_count: int, subsequence: Subsequence):
        self._file_path = file_path
        self._component_count = component_count
        self._subsequence = subsequence

    @property
    def file_path(self) -> str:
        return self._file_path

    @property
    def component_count(self) -> int:
        return self._component_count

    @property
    def subsequence(self) -> Subsequence:
        return self._subsequence

    def distance(self) -> tuple[int, int]:
        """
        For sorting: fewer path components used for the match first, then a denser match.
        """
        return (self.component_count, self.subsequence.distance)

    def colorized_file_path(self, color: str) -> str:
        return self.subsequence.colorize(source=self.file_path, color=color)
