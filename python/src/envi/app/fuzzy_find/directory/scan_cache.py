from envi.app.fuzzy_find.directory.scan_input import DirectoryScanInput
from envi.app.fuzzy_find.directory.scan_result import DirectoryScanResult
from envi.app.fuzzy_find.utils import md5_sum

import os
import pickle


class DirectoryScanCache:
    """
    Directory scans saved in files, for big directories that take long to scan.
    A scan is kept if it found at least cache_min_entries entries and took at
    least cache_min_duration seconds, and used for cache_max_lifetime seconds.
    """

    _CACHE_FILE_EXT = ".pkl"

    def __init__(self,
                 cache_dir_path: str,
                 cache_min_entries: int | None,
                 cache_min_duration: float | None,
                 cache_max_lifetime: float | None):
        self._cache_dir_path = os.path.expanduser(cache_dir_path)
        self._cache_min_entries = cache_min_entries
        self._cache_min_duration = cache_min_duration
        self._cache_max_lifetime = cache_max_lifetime

        os.makedirs(self._cache_dir_path, exist_ok=True)

    @property
    def cache_dir_path(self) -> str:
        return self._cache_dir_path

    def save(self, scan_input: DirectoryScanInput, scan_result: DirectoryScanResult):
        if scan_result.total_count < (self._cache_min_entries or 0):
            return
        elif (scan_result.chronometer.duration or 0.0) < (self._cache_min_duration or 0.0):
            return

        cache_file_path = self._get_cache_file_path(scan_input)

        with open(cache_file_path, "wb") as file:
            pickle.dump(scan_result, file)

    def load(self, scan_input: DirectoryScanInput) -> DirectoryScanResult | None:
        cache_file_path = self._get_cache_file_path(scan_input)

        if not os.path.isfile(cache_file_path):
            return None

        with open(cache_file_path, "rb") as file:
            try:
                cached_scan_result = pickle.load(file)
            except Exception:
                self.remove(scan_input)
                return None

            if self._is_too_old(cached_scan_result):
                self.remove(scan_input)
                return None

            return cached_scan_result

    def remove(self, scan_input: DirectoryScanInput) -> None:
        cache_file_path = self._get_cache_file_path(scan_input)

        if os.path.isfile(cache_file_path):
            os.remove(cache_file_path)

    def info(self) -> tuple[int, int]:
        """
        The number of cached scans, and their total size in bytes.
        """
        file_paths = self._cache_file_paths()
        return (len(file_paths), sum(os.path.getsize(path) for path in file_paths))

    def clear(self) -> int:
        """
        Removes all cached scans. Returns how many.
        """
        file_paths = self._cache_file_paths()
        for path in file_paths:
            os.remove(path)

        return len(file_paths)

    def _cache_file_paths(self) -> list[str]:
        # Only the cache's own files: never anything else that's in the directory.
        return [
            entry.path
                for entry in os.scandir(self.cache_dir_path)
                    if entry.is_file(follow_symlinks=False) and entry.name.endswith(self._CACHE_FILE_EXT)
        ]

    def _get_cache_file_path(self, scan_input: DirectoryScanInput) -> str:
        return os.path.join(
            self.cache_dir_path,
            self._get_cache_file_name(scan_input),
        )

    def _get_cache_file_name(self, scan_input: DirectoryScanInput) -> str:
        # Inode numbers repeat across filesystems (each root is inode 2 on ext4), so the device too.
        stat = os.stat(scan_input.dir_path)
        hash_sum = md5_sum(sorted(scan_input.skip_subdirs))
        return f"{stat.st_dev}-{stat.st_ino}-{hash_sum}{self._CACHE_FILE_EXT}"

    def _is_too_old(self, scan_result: DirectoryScanResult) -> bool:
        return self._cache_max_lifetime is not None and \
               self._cache_max_lifetime < scan_result.lifetime()
