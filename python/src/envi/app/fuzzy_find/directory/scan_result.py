from envi.app.fuzzy_find.directory.entry import DirectoryEntry
from envi.chronometer import Chronometer


class DirectoryScanResult:
    """
    The files and subdirectories of a scan, and how long it took. Pickled by DirectoryScanCache.
    """

    def __init__(self) -> None:
        self._files: list[DirectoryEntry] = []
        self._subdirs: list[DirectoryEntry] = []
        self._chronometer = Chronometer()

    @property
    def files(self) -> list[DirectoryEntry]:
        return self._files

    @property
    def subdirs(self) -> list[DirectoryEntry]:
        return self._subdirs

    @property
    def chronometer(self) -> Chronometer:
        return self._chronometer

    @property
    def total_count(self) -> int:
        return len(self.files) + len(self.subdirs)

    def lifetime(self) -> float:
        return Chronometer.now() - self.chronometer.ts_started

    def add_file(self, entry: DirectoryEntry) -> None:
        self.files.append(entry)

    def add_subdir(self, entry: DirectoryEntry) -> None:
        self.subdirs.append(entry)
