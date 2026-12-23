from envi.shell import Shell

import os
import re
import subprocess
from dataclasses import dataclass
from typing import Literal


class GitError(Exception):
    pass


@dataclass(frozen=True)
class GitCommit:
    date_time: str
    hash: str
    short_hash: str
    message: str


Pager = Literal["none", "default", "less"]


class Git:
    """The git commands got runs, through Shell so they can be logged."""

    _project_dir_path: str | None = None

    @classmethod
    def project_dir_path(cls) -> str:
        """The repository's root. Raises GitError outside a repository."""
        if cls._project_dir_path is None:
            dir_path = Shell.execute("git rev-parse --show-toplevel", capture_output=True).rstrip("\n")
            if dir_path == "":
                raise GitError(f"Current working directory '{os.getcwd()}' is not in a git repository")
            cls._project_dir_path = dir_path
        return cls._project_dir_path

    @classmethod
    def abs_path(cls, file_path: str) -> str:
        """file_path is relative to the repository's root."""
        return os.path.join(cls.project_dir_path(), file_path)

    @classmethod
    def rel_path(cls, file_path: str) -> str:
        """file_path, relative to the repository's root, made relative to the current directory."""
        return os.path.relpath(cls.abs_path(file_path))

    @classmethod
    def add(cls, file_path: str) -> None:
        Shell.execute(["git", "add", "--", file_path])

    @classmethod
    def reset(cls, file_path: str) -> None:
        Shell.execute(["git", "reset", "--", file_path])

    @classmethod
    def checkout(cls, file_path: str) -> None:
        Shell.execute(["git", "checkout", "--", file_path])

    @classmethod
    def move(cls, file_path: str, new_file_path: str) -> None:
        Shell.execute(["git", "mv", "--", file_path, new_file_path])

    @classmethod
    def commit(cls, message: str) -> None:
        Shell.execute(["git", "commit", "-m", message])

    @classmethod
    def commit_amend(cls, message: str | None = None) -> None:
        if message is None:
            Shell.execute(["git", "commit", "--amend"])
        else:
            Shell.execute(["git", "commit", "--amend", "-m", message])

    @classmethod
    def push(cls) -> None:
        Shell.execute(["git", "push", "origin", "HEAD"])

    @classmethod
    def pull(cls) -> None:
        Shell.execute(["git", "pull", "origin", cls.current_branch()])

    @classmethod
    def current_branch(cls) -> str:
        return Shell.execute("git branch --show-current", capture_output=True).strip()

    @classmethod
    def last_commit_hashes(cls, max_n: int) -> list[str]:
        """Newest first."""
        return Shell.execute(["git", "log", f"--max-count={max_n}", "--pretty=format:%H"], capture_output=True).split()

    @classmethod
    def unpushed_commit_hashes(cls, max_n: int) -> list[str]:
        """Up to max_n commits of HEAD that no remote-tracking branch contains, newest first."""
        return Shell.execute(
            ["git", "rev-list", f"--max-count={max_n}", "HEAD", "--not", "--remotes"],
            capture_output=True,
        ).split()

    @classmethod
    def is_commit_pushed(cls, commit_hash: str) -> bool:
        """True if a remote-tracking branch contains the commit."""
        output = Shell.execute(["git", "rev-list", "--max-count=1", commit_hash, "--not", "--remotes"], capture_output=True)
        return output.strip() == ""

    @classmethod
    def _diff_args(cls,
                   staged: bool,
                   ignore_all_space: bool = False,
                   word_diff_color: bool = False,
                   minimal: bool = False,
                   new_file: bool = False) -> list[str]:
        args: list[str] = []
        if staged:
            args.append("--staged")
        if ignore_all_space:
            args.append("--ignore-all-space")
        if word_diff_color:
            args.append("--word-diff=color")
        if minimal:
            args.append("--minimal")
        if new_file:
            # An untracked file: compare it with nothing.
            args.extend(["--no-index", "/dev/null"])
        return args

    @classmethod
    def diff_line_count(cls, file_path: str, **kwargs: bool) -> int:
        output = Shell.execute(["git", "--no-pager", "diff", *cls._diff_args(**kwargs), "--", file_path], capture_output=True)
        return len(output.splitlines())

    @classmethod
    def diff(cls, file_path: str, pager: Pager = "default", **kwargs: bool) -> None:
        """
        pager: "none" prints the diff directly, "default" uses git's pager,
        "less" uses less (git's pager.diff setting, e.g. diff-highlight, still applies).
        """
        args = [*cls._diff_args(**kwargs), "--", file_path]

        match pager:
            case "none":
                Shell.execute(["git", "--no-pager", "diff", *args])
            case "default":
                Shell.execute(["git", "diff", *args])
            case "less":
                Shell.execute(["git", "diff", *args], env={**os.environ, "GIT_PAGER": "less"})
            case _:
                raise ValueError(f"Unknown pager='{pager}'")

    @classmethod
    def log(cls, n: int) -> list[GitCommit]:
        output = Shell.execute(
            ["git", "log", f"--max-count={n}", "--date=format:%a %d/%m %H:%M:%S", "--pretty=format:[%ad] %H %h %s"],
            capture_output=True,
        )

        commits: list[GitCommit] = []
        for line in output.splitlines():
            if match := re.search(r"^(\[[^\]]+\])\s+([0-9a-f]+)\s+([0-9a-f]+)\s(.*)$", line):
                commits.append(GitCommit(
                    date_time=match.group(1),
                    hash=match.group(2),
                    short_hash=match.group(3),
                    message=match.group(4),
                ))
            else:
                raise GitError(f"Unexpected format of `git log` line:\n{line}")
        return commits

    @classmethod
    def show(cls, commit_hash: str) -> None:
        Shell.execute(["git", "show", commit_hash])

    @classmethod
    def status(cls, untracked_files: Literal["normal", "all"]) -> str:
        """`git status --porcelain -z`: NUL-separated records, paths unquoted."""
        return Shell.execute(
            ["git", "status", "--porcelain", "-z", f"--untracked-files={untracked_files}"],
            capture_output=True,
        )

    @classmethod
    def edit(cls, file_path: str) -> None:
        """Open the file in git's editor (core.editor, $VISUAL, $EDITOR or vi)."""
        editor = subprocess.run(["git", "var", "GIT_EDITOR"], capture_output=True, text=True).stdout.strip() or "vi"
        # The editor setting may hold arguments, so let the shell split it, as git does.
        subprocess.run(["sh", "-c", f'{editor} "$@"', editor, file_path])
