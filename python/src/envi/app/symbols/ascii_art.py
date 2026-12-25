from envi.app.symbols.keywords import match_keywords

from dataclasses import dataclass


@dataclass(frozen=True)
class AsciiArt:
    """
    A picture made of characters, not only ASCII ones: one line or several.
    """

    text:     str
    name:     str
    keywords: str = ""  # Words to find it by, besides those of its name


# In the order they are printed. Write several lines as a raw string: r"""...""".
ASCII_ARTS: list[AsciiArt] = [
    AsciiArt("༼ つ ◕_◕ ༽つ", name="Give", keywords="hug take please hands"),
]


def find_ascii_arts(keywords: list[str], arts: list[AsciiArt] = ASCII_ARTS) -> list[AsciiArt]:
    """
    The arts that match all keywords, the best matches first.
    """
    found: list[tuple[int, AsciiArt]] = []
    for art in arts:
        rank = match_keywords(keywords, f"{art.name} {art.keywords}")
        if rank is not None:
            found.append((rank, art))

    found.sort(key=lambda item: -item[0])

    return [art for _, art in found]
