from envi.app.fuzzy_find.directory.entry import DirectoryEntry
from envi.app.fuzzy_find.directory.scan_result import DirectoryScanResult
from envi.app.fuzzy_find.error import FuzzyFindError

import os
import subprocess


class GitFileScanner:
    """
    Lists the files under a directory that `git status` lists: added, modified, renamed (the new name), copied
    and untracked. Deleted files are left out, and so are .gitignore'd ones. Gives a scan like DirectoryScanner,
    with files only, relative to the directory.
    """

    def scan(self, dir_path: str) -> DirectoryScanResult:
        top_dir_path = self._git(dir_path, "rev-parse", "--show-toplevel").rstrip("\n")

        # -z: one entry per path, no quoting. A rename or a copy is followed by an extra entry, its old path.
        entries = self._git(dir_path, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--", ".").split("\0")

        # git gives real paths, so compare with the real path of dir_path, e.g. when ~/prj is a symlink.
        real_dir_path = os.path.realpath(dir_path)

        file_paths: set[str] = set()
        index = 0
        while index < len(entries):
            entry = entries[index]
            index += 1
            if len(entry) < 4:
                continue

            status, path = entry[:2], entry[3:]
            if "R" in status or "C" in status:
                index += 1

            full_path = os.path.join(top_dir_path, path)

            # Gone: deleted. A directory: a submodule.
            if os.path.lexists(full_path) and not os.path.isdir(full_path):
                file_paths.add(os.path.relpath(full_path, real_dir_path))

        scan_result = DirectoryScanResult()
        for file_path in sorted(file_paths):
            path, name = os.path.split(file_path)
            scan_result.add_file(DirectoryEntry(name=name, path=path or None))

        scan_result.chronometer.stop()

        return scan_result

    @staticmethod
    def _git(dir_path: str, *args: str) -> str:
        try:
            result = subprocess.run(
                ["git", "-C", dir_path, *args],
                capture_output=True,
                text=True,
                errors="surrogateescape",
            )
        except FileNotFoundError:
            raise FuzzyFindError("File class GIT needs git, which isn't installed") from None

        if result.returncode != 0:
            raise FuzzyFindError(f"Directory '{dir_path}' is not in a git repository")

        return result.stdout
