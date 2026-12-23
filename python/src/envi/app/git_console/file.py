from dataclasses import dataclass
from enum import Enum


class Status(Enum):
    """One letter of the XY status code of `git status --porcelain`."""

    NONE         = " "
    MODIFIED     = "M"
    TYPE_CHANGED = "T"
    ADDED        = "A"
    DELETED      = "D"
    RENAMED      = "R"
    COPIED       = "C"
    UNMERGED     = "U"
    UNTRACKED    = "?"
    IGNORED      = "!"


_NOT_CHANGED = (Status.NONE, Status.UNTRACKED, Status.IGNORED)


@dataclass(frozen=True)
class FileStatus:
    staged: Status    # X: the index compared to HEAD
    unstaged: Status  # Y: the working tree compared to the index

    @classmethod
    def of(cls, code: str) -> "FileStatus":
        """Parse a two-letter XY code such as 'M ', ' D', 'R ' or '??'."""
        if len(code) != 2:
            raise ValueError(f"Unknown status code '{code}'")
        return cls(staged=Status(code[0]), unstaged=Status(code[1]))

    @property
    def is_unmerged(self) -> bool:
        """A merge conflict: either side is U, or both added or both deleted."""
        return (Status.UNMERGED in (self.staged, self.unstaged)
                or (self.staged, self.unstaged) in ((Status.ADDED, Status.ADDED), (Status.DELETED, Status.DELETED)))

    @property
    def is_staged(self) -> bool:
        return not self.is_unmerged and self.staged not in _NOT_CHANGED

    @property
    def is_unstaged(self) -> bool:
        return not self.is_unmerged and self.unstaged not in _NOT_CHANGED

    @property
    def is_untracked(self) -> bool:
        return self.staged == Status.UNTRACKED and self.unstaged == Status.UNTRACKED

    def __str__(self) -> str:
        return self.staged.value + self.unstaged.value


class Section(Enum):
    """The groups of the file list, in the order they're shown."""

    UNMERGED  = 0
    STAGED    = 1
    UNSTAGED  = 2
    UNTRACKED = 3

    def __lt__(self, other: object) -> bool:
        if isinstance(other, Section):
            return self.value < other.value
        return NotImplemented


class File:
    def __init__(self, path: str, status: FileStatus, old_path: str | None = None):
        self._path = path
        self._old_path = old_path
        self._status = status

    @property
    def path(self) -> str:
        """Relative to the repository's root."""
        return self._path

    @property
    def old_path(self) -> str | None:
        """The path before a rename or copy."""
        return self._old_path

    @property
    def status(self) -> FileStatus:
        return self._status

    @property
    def section(self) -> Section:
        if self.status.is_unmerged:
            return Section.UNMERGED
        if self.status.is_staged:
            return Section.STAGED
        if self.status.is_unstaged:
            return Section.UNSTAGED
        return Section.UNTRACKED
