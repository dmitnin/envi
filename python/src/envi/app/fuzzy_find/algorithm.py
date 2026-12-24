from envi.term.color import TermColor
from envi.term.colors import RESET
from envi.utils.list import is_ordered

import re


def split_by_regex_matches(source: str, regexes: list[re.Pattern[str]]) -> list[tuple[str, int]]:
    """
    Split the source string by the boundaries of regex matches.
    Returns a list of tuples: (substring, number_of_matched_regexes)
    """
    deltas: list[tuple[int, int]] = []
    for regex in regexes:
        if match := regex.search(source):
            deltas.append((match.start(), +1))
            deltas.append((match.end(), -1))

    # Sort deltas by source index
    deltas.sort(key=lambda d: d[0])

    result: list[tuple[str, int]] = []

    prev_pos = 0
    current_count = 0

    def append_to_result(pos: int) -> None:
        if prev_pos < pos:
            result.append((source[prev_pos:pos], current_count))

    i = 0
    while i < len(deltas):
        pos = deltas[i][0]

        next_count = current_count
        while i < len(deltas) and deltas[i][0] == pos:
            next_count += deltas[i][1]
            i += 1

        if next_count != current_count:
            append_to_result(pos)
            prev_pos = pos
            current_count = next_count

    assert current_count == 0
    append_to_result(len(source))

    return result


class Subsequence:
    def __init__(self, indexes: list[int] | None = None):
        indexes = indexes or []
        if not is_ordered(indexes, lambda a, b: a < b):
            raise ValueError("Could not create Subsequence: Indexes are not ordered")
        self._indexes: list[int] = indexes.copy()

    @property
    def indexes(self) -> list[int]:
        return self._indexes

    @property
    def first_index(self) -> int:
        return self.indexes[0]

    @property
    def last_index(self) -> int:
        return self.indexes[-1]

    @property
    def distance(self) -> int:
        return self.last_index - self.first_index

    def append(self, index: int) -> None:
        if len(self._indexes) > 0 and self.last_index >= index:
            raise ValueError(f"Not ascending order while trying to append index={index}")

        self._indexes.append(index)

    @classmethod
    def combined(cls, subsequences: list["Subsequence"]) -> "Subsequence":
        """
        All the indexes of the subsequences, each once, in order.
        """
        return cls(indexes=sorted({index for subsequence in subsequences for index in subsequence.indexes}))

    def shift(self, delta: int) -> "Subsequence":
        if delta < 0:
            raise ValueError(f"Cannot shift subsequence by negative delta={delta}")

        for i in range(len(self._indexes)):
            self._indexes[i] += delta

        return self

    def colorize(self, source: str, color: TermColor | str) -> str:
        result = ""

        plain_begin = 0

        i = 0
        while i < len(self.indexes) and self.indexes[i] < len(source):
            color_begin = self.indexes[i]
            color_end = color_begin + 1
            i += 1

            if plain_begin < color_begin:
                result += source[plain_begin:color_begin]

            while i < len(self.indexes) and self.indexes[i] == color_end:
                color_end += 1
                i += 1

            result += (color + source[color_begin:color_end] + RESET)

            plain_begin = color_end

        if plain_begin < len(source):
            result += source[plain_begin:]

        return result


def find_subsequence(source: str, pattern: str, ignore_case: bool = True) -> Subsequence | None:
    if pattern == "":
        raise ValueError("Empty pattern")

    if len(source) < len(pattern):
        return None

    result = Subsequence()

    source_index = 0
    pattern_index = 0

    while source_index < len(source):
        source_char, pattern_char = source[source_index], pattern[pattern_index]
        if source_char == pattern_char or (ignore_case and source_char.lower() == pattern_char.lower()):
            result.append(source_index)

            pattern_index += 1
            if pattern_index == len(pattern):
                return result

        source_index += 1

    return None

def find_shortest_subsequence(source: str, pattern: str, end_index: int, ignore_case: bool = True) -> Subsequence | None:
    """
    Find the shortest subsequence (with the minimum `distance`) among all source suffixes:
        source[0:]
        source[1:]
        ...
        source[end_index-1:]
    """
    result = None

    for start_index in range(end_index):
        subsequence = find_subsequence(source[start_index:], pattern, ignore_case=ignore_case)
        if subsequence is None:
            # If `source[i:]` doesn't contain `pattern`, no way `source[i+1:]` does
            break

        if result is None or subsequence.distance < result.distance:
            result = subsequence.shift(start_index)

    return result
