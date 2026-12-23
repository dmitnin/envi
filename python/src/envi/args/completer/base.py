from envi.args.completer.find_result import FindResult

import re
from collections.abc import Callable


class Completer:
    """
    Shared parts of the file and directory completers.
    """

    def __init__(self, skip_dirs: set[str] | None = None):
        self._skip_dirs = skip_dirs or set()

    @classmethod
    def _split(cls, arg: str) -> tuple[str, str]:
        """
        Split the typed word into its directory part, kept as typed ("" or ending in "/"), and a name prefix.
        """
        match = re.match(r"^(.*/)?([^/]*)$", arg)
        assert match is not None

        return (match.group(1) or "", match.group(2))

    @classmethod
    def _is_visible(cls, name: str, prefix: str) -> bool:
        """
        Hidden names, starting with ".", are offered only once the prefix starts with "." too, as bash does.
        """
        return name.startswith(prefix) and (prefix.startswith(".") or not name.startswith("."))

    def _dir_name_matches(self, dir_name: str) -> bool:
        return dir_name not in self._skip_dirs

    @classmethod
    def _scan_top(cls,
                  dir_part: str,
                  prefix: str,
                  filter_file: Callable[[str], bool],
                  filter_dir: Callable[[str], bool]) -> tuple[FindResult, int]:
        """
        Scan the typed directory for visible names that start with prefix.
        """
        find_result = FindResult(dir_path=dir_part or ".")

        scanned = find_result.scan(
            filter_file  = lambda name: cls._is_visible(name, prefix) and filter_file(name),
            filter_dir   = lambda name: cls._is_visible(name, prefix) and filter_dir(name),
            include_dots = prefix in (".", ".."),
        )

        return (find_result, scanned)
