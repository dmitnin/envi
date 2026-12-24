from envi.app.fuzzy_find.directory.entry import DirectoryEntry
from envi.app.fuzzy_find.directory.scan_cache import DirectoryScanCache
from envi.app.fuzzy_find.directory.scan_input import DirectoryScanInput
from envi.app.fuzzy_find.directory.scan_result import DirectoryScanResult

import os
from collections.abc import Callable


# Called for each directory before it's listed: its path, the directories scanned so far, and those found so far.
ScanProgressCallback = Callable[[str, int, int], None]


class DirectoryScanner:
    """
    Lists a directory tree, from the cache if there's a fresh scan in it. Symlinks are skipped.
    """

    def __init__(self, cache: DirectoryScanCache | None = None, on_progress: ScanProgressCallback | None = None):
        self._cache = cache
        self._on_progress = on_progress

    def scan(self, scan_input: DirectoryScanInput) -> tuple[DirectoryScanResult, bool]:
        """
        The scan, and whether it came from the cache.
        """
        if self._cache is not None:
            scan_result = self._cache.load(scan_input=scan_input)
            if scan_result is not None:
                return (scan_result, True)

        scan_result = self._do_scan(scan_input)

        if self._cache is not None:
            self._cache.save(scan_input=scan_input, scan_result=scan_result)

        return (scan_result, False)

    def _do_scan(self, scan_input: DirectoryScanInput) -> DirectoryScanResult:
        if not os.path.isdir(scan_input.dir_path):
            raise ValueError(f"The specified path '{scan_input.dir_path}' is not a valid directory")

        scan_result = DirectoryScanResult()
        scanned_count = 0
        found_count = 1

        def walk(current_dir_path: str) -> None:
            nonlocal scanned_count, found_count

            if self._on_progress is not None:
                self._on_progress(current_dir_path, scanned_count, found_count)

            scanned_count += 1

            try:
                file_names = os.listdir(current_dir_path)
            except (PermissionError, FileNotFoundError, NotADirectoryError):
                return

            current_rel_path = os.path.relpath(current_dir_path, start=scan_input.dir_path)
            if current_rel_path == ".":
                current_rel_path = None

            subdir_paths: list[str] = []
            for file_name in file_names:
                entry = DirectoryEntry(name=file_name, path=current_rel_path)

                file_path = os.path.join(current_dir_path, file_name)

                if os.path.islink(file_path):
                    continue
                elif os.path.isfile(file_path):
                    scan_result.add_file(entry)
                elif os.path.isdir(file_path):
                    if scan_input.is_subdir_to_skip(file_name):
                        continue

                    scan_result.add_subdir(entry)
                    subdir_paths.append(file_path)

            # All subdirectories are counted as found before any is scanned, for a meaningful progress.
            found_count += len(subdir_paths)
            for subdir_path in subdir_paths:
                walk(subdir_path)

        walk(scan_input.dir_path)

        scan_result.chronometer.stop()

        return scan_result
