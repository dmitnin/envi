from envi.app.fuzzy_find.error import FuzzyFindError
from envi.app.fuzzy_find.file_classes import GIT_FILE_CLASS, get_file_class_regex, looks_like_file_class
from envi.app.fuzzy_find.globs import glob_to_regex_string

import hashlib
import re


def pattern_to_regex(pattern: str, ignore_case: bool = False) -> re.Pattern[str]:
    """
    A regex for a file class like PY, or for a glob that matches a whole file name.
    """
    if pattern == GIT_FILE_CLASS:
        raise FuzzyFindError(f"File class {GIT_FILE_CLASS} can only be a PATTERN, not in --include or --exclude")

    if looks_like_file_class(pattern):
        regex = get_file_class_regex(pattern)
        if regex is None:
            raise FuzzyFindError(f"Unknown file class '{pattern}'")

        return regex

    return re.compile("^" + glob_to_regex_string(pattern) + "$", re.IGNORECASE if ignore_case else 0)


def split_string(value: str | None, separator: str) -> list[str]:
    """
    Split by one or more separators; no empty items. None gives [].
    """
    if value is None:
        return []

    return [s for s in re.split(f"(?:{re.escape(separator)})+", value) if s != ""]


def normalize_dir_path(dir_path: str) -> str:
    """
    Remove repeated slashes, "/./" and a trailing slash, except for "/".
    """
    dir_path = re.sub(r"/{2,}", "/", dir_path)
    dir_path = re.sub(r"/\.(?=/)", "", dir_path)
    dir_path = re.sub(r"/\.$", "/", dir_path)

    if dir_path.endswith("/") and dir_path != "/":
        dir_path = dir_path.rstrip("/")

    return dir_path


def md5_sum(values: list[str]) -> str:
    hash_obj = hashlib.md5()

    for value in values:
        hash_obj.update(value.encode("utf-8"))

    return hash_obj.hexdigest()
