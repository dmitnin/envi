from envi.app.fuzzy_find.algorithm import Subsequence
from envi.term.color import TermColor


class MatchedFilePath:
    """
    A path that matched a pattern, with the indexes of the matched characters.
    """

    def __init__(self,
                 file_path: str,
                 component_count: int,
                 subsequence: Subsequence,
                 distance: tuple[int, int] | None = None):
        """
        distance: for sorting, fewer path components used for the match first, then a denser match;
        by default from component_count and subsequence.
        """
        self._file_path = file_path
        self._component_count = component_count
        self._subsequence = subsequence
        self._distance = distance if distance is not None else (component_count, subsequence.distance)

    @classmethod
    def combined(cls, matches: list["MatchedFilePath"]) -> "MatchedFilePath":
        """
        One match of a path from the matches of several patterns: all their characters, the sums of their
        component counts and distances.
        """
        if len(matches) == 1:
            return matches[0]

        return cls(
            file_path       = matches[0].file_path,
            component_count = sum(match.component_count for match in matches),
            subsequence     = Subsequence.combined([match.subsequence for match in matches]),
            distance        = (
                sum(match.distance[0] for match in matches),
                sum(match.distance[1] for match in matches),
            ),
        )

    @property
    def file_path(self) -> str:
        return self._file_path

    @property
    def component_count(self) -> int:
        return self._component_count

    @property
    def subsequence(self) -> Subsequence:
        return self._subsequence

    @property
    def distance(self) -> tuple[int, int]:
        return self._distance

    def colorized_file_path(self, color: TermColor | str) -> str:
        return self.subsequence.colorize(source=self.file_path, color=color)
