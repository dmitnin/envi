from dataclasses import dataclass


@dataclass(frozen=True)
class GrepOptions:
    ignore_case: bool
    whole_words: bool
