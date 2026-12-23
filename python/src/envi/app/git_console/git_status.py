from envi.app.git_console.file import File, FileStatus
from envi.app.git_console.git import Git, GitError


def parse_git_status(output: str) -> list[File]:
    """
    Parse `git status --porcelain -z`. Each record is 'XY PATH', NUL-terminated;
    a rename or copy is followed by one more record, the old path.
    """
    records = output.split("\0")
    files: list[File] = []

    i = 0
    while i < len(records):
        record = records[i]
        i += 1
        if record == "":
            continue

        if len(record) < 4 or record[2] != " ":
            raise GitError(f"Unexpected `git status` record {record!r}")
        try:
            status = FileStatus.of(record[:2])
        except ValueError as e:
            raise GitError(f"Unexpected `git status` record {record!r}: {e}") from e

        old_path = None
        if "R" in record[:2] or "C" in record[:2]:
            if i >= len(records) or records[i] == "":
                raise GitError(f"No old path after `git status` record {record!r}")
            old_path = records[i]
            i += 1

        files.append(File(path=record[3:], status=status, old_path=old_path))

    return files


def git_status(expand_untracked_dirs: bool = False) -> list[File]:
    """
    The changed and untracked files; with expand_untracked_dirs, the files inside untracked directories too.
    """
    return parse_git_status(Git.status(untracked_files="all" if expand_untracked_dirs else "normal"))
