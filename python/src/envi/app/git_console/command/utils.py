from envi.app.git_console.colors import Color, Colors
from envi.app.git_console.git import Git

import re


def print_error(what: str) -> None:
    print(Colors.ERROR(f"[ERROR] {what}"))


def normalize_git_message(message: str) -> str:
    """
    Strip the message and collapse whitespace runs to single spaces.
    """
    return re.sub(r"\s+", " ", message.strip())


def check_git_message(message: str) -> bool:
    """
    Print an error and return False if the message breaks the house style.
    """
    if not message.endswith("."):
        print_error("Commit message does not end with '.'")
        return False
    return True


def print_git_log(n: int) -> None:
    """
    The last n commits, unpushed ones in bold.
    """
    unpushed = set(Git.unpushed_commit_hashes(max_n=n))

    for commit_no, commit in enumerate(Git.log(n=n), start=1):
        line_color = Color(bold=commit.hash in unpushed)
        print(
            f"{line_color(Colors.GIT_LOG_DATE_TIME(commit.date_time))} "
            f"{line_color(Colors.GIT_LOG_COMMIT_HASH(commit.short_hash))} "
            f"{line_color(Colors.GIT_LOG_COMMIT_MESSAGE(commit_no))}) "
            f"{line_color(Colors.GIT_LOG_COMMIT_MESSAGE(commit.message))}"
        )
