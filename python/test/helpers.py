"""Shared test helpers. Not a test module: discover only loads test*.py."""

import contextlib
import os
import subprocess
import tempfile
import unittest
from collections.abc import Generator
from unittest import mock


@contextlib.contextmanager
def silence_fd(fd: int) -> Generator[None]:
    """Send a file descriptor to /dev/null, e.g. for the output of subprocesses."""
    saved = os.dup(fd)
    with open(os.devnull, "w") as devnull:
        os.dup2(devnull.fileno(), fd)
    try:
        yield
    finally:
        os.dup2(saved, fd)
        os.close(saved)


class GitRepoTestCase(unittest.TestCase):
    """Runs each test in a new git repository, isolated from the user's git config."""

    def setUp(self) -> None:
        self._old_cwd = os.getcwd()
        self._temp_dir = tempfile.TemporaryDirectory()
        self.repo = os.path.realpath(self._temp_dir.name)

        env = {
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_PAGER": "cat",
            "GIT_EDITOR": "echo edited >>",
            "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
            "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.invalid",
        }
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)

        os.chdir(self.repo)
        self.git("init", "-q", "-b", "master")

    def tearDown(self) -> None:
        os.chdir(self._old_cwd)
        self._temp_dir.cleanup()

    def git(self, *args: str, check: bool = True) -> str:
        return subprocess.run(["git", *args], check=check, capture_output=True, text=True).stdout

    def write(self, name: str, text: str) -> None:
        os.makedirs(os.path.dirname(os.path.join(self.repo, name)), exist_ok=True)
        with open(os.path.join(self.repo, name), "w", encoding="utf-8") as file:
            file.write(text)

    def staged(self) -> list[str]:
        return self.git("diff", "--cached", "--name-only", "-z").split("\0")[:-1]
