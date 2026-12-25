from envi.app.symbols.keywords import match_keywords

import sys
import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True)
class UnicodeSymbol:
    char:     str
    keywords: str = ""  # Words to find it by, besides those of its Unicode name

    @property
    def name(self) -> str:
        return unicodedata.name(self.char).title()

    @property
    def code(self) -> str:
        return f"U+{ord(self.char):04X}"


# The favorites by category, in the order they are printed. A category's name is a keyword too.
UNICODE_SYMBOLS: dict[str, list[UnicodeSymbol]] = {
    "Smileys": [
        UnicodeSymbol("㋛", "smile face"),
        UnicodeSymbol("㋡", "smile face"),
        UnicodeSymbol("☺", "smile"),
    ],
    "Punctuation": [
        UnicodeSymbol("…", "dots"),
        UnicodeSymbol("⋮", "dots menu"),
    ],
    "Blocks": [
        UnicodeSymbol(char) for char in "█▄▀▌▐░▒▓▘▝▖▗▚▞▙▛▜▟"
    ],
}


def find_unicode_symbols(keywords: list[str]) -> list[UnicodeSymbol]:
    """
    The symbols that match all keywords: the favorites, then the rest of
    Unicode, each with the best matches first.
    """
    favorites: list[tuple[int, UnicodeSymbol]] = []
    for category, symbols in UNICODE_SYMBOLS.items():
        for symbol in symbols:
            rank = match_keywords(keywords, f"{category} {symbol.name} {symbol.keywords}")
            if rank is not None:
                favorites.append((rank, symbol))

    favorite_chars = {symbol.char for symbols in UNICODE_SYMBOLS.values() for symbol in symbols}
    lower_keywords = [keyword.lower() for keyword in keywords]

    others: list[tuple[int, str, UnicodeSymbol]] = []
    for code in range(sys.maxunicode + 1):
        char = chr(code)
        name = unicodedata.name(char, "").lower()
        # The substring test is much faster than match_keywords() and rejects nearly every name.
        if not name or char in favorite_chars or not all(keyword in name for keyword in lower_keywords):
            continue

        rank = match_keywords(keywords, name)
        if rank is not None:
            others.append((rank, name, UnicodeSymbol(char)))

    # A name of fewer words is a more basic symbol: "Rightwards Arrow" goes before "Left Right Arrow".
    favorites.sort(key=lambda item: -item[0])
    others.sort(key=lambda item: (-item[0], len(item[1].split()), len(item[1])))

    return [symbol for _, symbol in favorites] + [symbol for _, _, symbol in others]
