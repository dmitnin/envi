"""Tests of bash/envi.sh, in a clone with a stub setup/run_all.sh."""

from envi.paths import BASH_DIR
from helpers import GitRepoTestCase

import os
import shutil
import subprocess
from typing import override


class TestEnviSh(GitRepoTestCase):
    """self.repo is the origin that the install, a clone of it, pulls from."""

    @override
    def setUp(self) -> None:
        super().setUp()
        shutil.copytree(BASH_DIR, os.path.join(self.repo, "bash"))
        self.write("setup/run_all.sh", '#!/bin/bash\necho "setup v1: $*"\n')
        os.chmod(os.path.join(self.repo, "setup/run_all.sh"), 0o755)
        self.commit("First")

        self.install = os.path.join(self.repo, ".git", "install")
        self.git("clone", "-q", self.repo, self.install)

    def commit(self, message: str) -> None:
        self.git("add", "--all")
        self.git("-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", message)

    def envi(self, *args: str) -> tuple[int, str]:
        process = subprocess.run(
            [os.path.join(self.install, "bash", "envi.sh"), *args],
            stdout = subprocess.PIPE,
            stderr = subprocess.STDOUT,
            text   = True,
        )
        return process.returncode, process.stdout

    def test_version(self) -> None:
        date_and_hash = self.git("log", "-1", "--date=iso", "--format=%cd (%h)").strip()
        self.assertEqual(self.envi("--version"), (0, f"envi {date_and_hash}\n"))

        with open(os.path.join(self.install, "setup", "run_all.sh"), "a") as file:
            file.write("# Local change\n")
        self.assertEqual(self.envi("--version"), (0, f"envi {date_and_hash}, modified\n"))

    def test_update(self) -> None:
        # The update also changes the running script itself.
        self.write("setup/run_all.sh", '#!/bin/bash\necho "setup v2: $*"\n')
        self.write("bash/envi.sh", "echo 'the new envi.sh ran'\n" * 200)
        self.commit("Second")

        rc, output = self.envi("update", "debian")
        self.assertEqual(rc, 0, output)
        self.assertIn(" Second\n", output)
        self.assertNotIn(" First\n", output)
        self.assertIn("setup v2: debian\n", output)
        self.assertNotIn("the new envi.sh ran", output)

    def test_update_nothing_new(self) -> None:
        rc, output = self.envi("update")
        self.assertEqual(rc, 0, output)
        self.assertIn("Nothing new to pull", output)
        self.assertIn("setup v1: \n", output)

    def test_update_failed_pull(self) -> None:
        self.write("setup/run_all.sh", "echo theirs\n")
        self.commit("Second")
        with open(os.path.join(self.install, "setup", "run_all.sh"), "a") as file:
            file.write("echo mine\n")

        rc, output = self.envi("update")
        self.assertEqual(rc, 1)
        self.assertIn("Couldn't update", output)
        self.assertNotIn("setup v1", output)

    def test_bad_arguments(self) -> None:
        for args in ((), ("upgrade",), ("update", "--help"), ("update", "debian", "termux")):
            with self.subTest(args=args):
                rc, output = self.envi(*args)
                self.assertEqual(rc, 1)
                self.assertNotIn("setup v1", output)
