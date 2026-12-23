import re


def looks_like_glob(pattern: str) -> bool:
    return "*" in pattern or "?" in pattern

def glob_to_regex_string(glob: str, greedy: bool = True) -> str:
    """
    A regex for a glob with * and ?; other characters match themselves.
    """
    def to_regex(s: str) -> str:
        if s == "*":
            return ".*" if greedy else ".*?"
        elif s == "?":
            return "."
        else:
            return re.escape(s)

    glob = re.sub(r"\*{2,}", "*", glob)
    glob = "".join([ to_regex(s) for s in re.split(r"(\*|\?)", glob) ])

    return glob

def glob_to_regex(glob: str, whole_string: bool, greedy: bool = True, ignore_case: bool = False) -> re.Pattern[str]:
    regex_str = glob_to_regex_string(glob, greedy=greedy)

    if whole_string:
        regex_str = "^" + regex_str + "$"

    return re.compile(regex_str, re.IGNORECASE if ignore_case else 0)
