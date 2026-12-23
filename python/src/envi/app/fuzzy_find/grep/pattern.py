from envi.app.fuzzy_find.grep.options import GrepOptions
from envi.app.fuzzy_find.globs import looks_like_glob, glob_to_regex_string
from dataclasses import dataclass
import re


@dataclass
class GrepPatternOptions:
    """
    How one grep pattern matches: set by the options and by the pattern's own marks.
    """
    negative: bool
    whole_words: bool
    ignore_case: bool


class GrepPattern:
    """
    A grep pattern with marks: "^abc", "~abc" or "abc~" for lines without abc;
    "[abc]" or "{abc}" for the whole word abc; * and ? are globs.
    """

    def __init__(self, pattern: str, grep_options: GrepOptions):
        self._options = GrepPatternOptions(
            negative=False,
            whole_words=grep_options.whole_words,
            ignore_case=grep_options.ignore_case,
        )

        if pattern.startswith("^"):
            self._options.negative = True
            pattern = pattern[1:]

        if pattern.startswith("~"):
            self._options.negative = True
            pattern = pattern[1:]

        if pattern.endswith("~"):
            self._options.negative = True
            pattern = pattern[:-1]

        if match := re.match(r"^\[(.*)\]$", pattern):
            self._options.whole_words = True
            pattern = match.group(1)

        if match := re.match(r"^\{(.*)\}$", pattern):
            self._options.whole_words = True
            pattern = match.group(1)

        self._pattern = pattern

    @property
    def pattern(self) -> str:
        return self._pattern

    @property
    def options(self) -> GrepPatternOptions:
        return self._options

    def to_regex(self) -> re.Pattern[str]:
        """
        A regex for highlighting the matches.
        """
        if self.options.negative:
            # A regex that never matches anything -> Do not highlight -v patterns
            return re.compile(r"^$")

        if looks_like_glob(self.pattern):
            regex_str = glob_to_regex_string(self.pattern, greedy=False)
        else:
            regex_str = re.escape(self.pattern)

        if self.options.whole_words:
            # pattern = r"(?:^|\b)" + pattern + r"(?:\b|$)"
            regex_str = r"(?:^|(?<=[^A-Za-z0-9_]))" + regex_str + r"(?:$|(?=[^A-Za-z0-9_]))"

        return re.compile(regex_str, re.IGNORECASE if self.options.ignore_case else 0)

    def to_grep_args(self) -> list[str]:
        """
        The arguments of grep, not quoted for the shell.
        """
        result: list[str] = []

        if self.options.negative:
            result.append("-v")

        if self.options.ignore_case:
            result.append("-i")

        if self.options.whole_words:
            result.append("-w")

        # -e: a pattern that starts with "-" isn't an option.
        if looks_like_glob(self.pattern):
            result += ["-P", "-e", glob_to_regex_string(self.pattern, greedy=False)]
        else:
            result += ["-F", "-e", self.pattern]

        return result
