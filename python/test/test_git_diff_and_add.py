import git_diff_and_add
from helpers import GitRepoTestCase, silence_fd

import contextlib
import io
import os
import tempfile
import unittest
from unittest import mock


class TestGitDiffAndAdd(GitRepoTestCase):

    def setUp(self) -> None:
        super().setUp()
        for name in ("a.txt", "b.txt", "it's here.txt", "gone.txt"):
            self.write(name, "one\n")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "init")

        self.write("a.txt", "two\n")
        self.write("b.txt", "two\n")
        self.write("it's here.txt", "two\n")
        os.remove("gone.txt")
        self.write("untracked.txt", "new\n")
        os.mkdir("sub")

    def run_main(self, answers: str, cwd: str = ".") -> tuple[int, str]:
        os.chdir(os.path.join(self.repo, cwd))
        stdout = io.StringIO()
        with mock.patch("sys.stdin", io.StringIO(answers)), contextlib.redirect_stdout(stdout), \
                silence_fd(1):
            code = git_diff_and_add.main([])
        return code, stdout.getvalue()

    def test_modified_files(self) -> None:
        self.assertEqual(git_diff_and_add.modified_files(), ["a.txt", "b.txt", "it's here.txt"])

    def test_add_skip_add(self) -> None:
        code, out = self.run_main("a\ns\na\n")

        self.assertEqual(code, 0)
        self.assertEqual(self.staged(), ["a.txt", "it's here.txt"])
        self.assertIn("(1/3) a.txt git> ", out)
        self.assertIn("(3/3) it's here.txt git> ", out)

    def test_quit(self) -> None:
        self.run_main("a\nq\n")
        self.assertEqual(self.staged(), ["a.txt"])

    def test_end_of_input_quits(self) -> None:
        code, _ = self.run_main("s\n")
        self.assertEqual((code, self.staged()), (0, []))

    def test_unknown_answer_shows_help(self) -> None:
        _, out = self.run_main("x\nq\n")
        self.assertIn(git_diff_and_add.HELP, out)

    def test_edit_then_add(self) -> None:
        self.run_main("e\na\nq\n")

        with open("a.txt", encoding="utf-8") as file:
            self.assertEqual(file.read(), "two\nedited\n")
        self.assertEqual(self.staged(), ["a.txt"])

    def test_works_from_subdirectory(self) -> None:
        self.run_main("a\n", cwd="sub")
        self.assertEqual(self.staged(), ["a.txt"])

    def test_nothing_modified(self) -> None:
        self.git("add", "-u")
        code, out = self.run_main("")
        self.assertEqual((code, out), (0, "No modified files\n"))

    def test_not_a_repository(self) -> None:
        with tempfile.TemporaryDirectory() as other:
            os.chdir(other)
            stderr = io.StringIO()
            with mock.patch.dict(os.environ, {"GIT_CEILING_DIRECTORIES": os.path.dirname(other)}), \
                    contextlib.redirect_stderr(stderr):
                code = git_diff_and_add.main([])
        self.assertEqual(code, 1)
        self.assertIn("Error:", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
