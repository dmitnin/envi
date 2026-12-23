class DirectoryEntry:
    """
    A file or a subdirectory found by a scan: its name and the path of its directory relative to the scanned one.
    """

    def __init__(self, name: str, path: str | None):
        self._name = name
        self._path = path

    @property
    def name(self) -> str:
        return self._name

    @property
    def path(self) -> str | None:
        return self._path

    @property
    def full_name(self) -> str:
        if self.path is None:
            return self.name
        else:
            return f"{self.path}/{self.name}"
