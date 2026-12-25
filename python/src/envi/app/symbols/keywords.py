import re


_WORD = re.compile(r"\w+")


def match_keywords(keywords: list[str], text: str) -> int | None:
    """
    How many of keywords are whole words of text, or None unless each of them
    starts some word of text. Case is ignored, and "right" is a whole word of
    "Rightwards Arrow".
    """
    words = _WORD.findall(text.lower())
    exact_count = 0

    for keyword in keywords:
        keyword = keyword.lower()
        if keyword in words or f"{keyword}wards" in words:
            exact_count += 1
        elif not any(word.startswith(keyword) for word in words):
            return None

    return exact_count
