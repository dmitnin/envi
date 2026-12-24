from envi.app.git_console.file import FileStatus, Section, Status
from envi.app.git_console.git import Git, GitError
from envi.app.git_console.git_status import parse_git_status
from envi.app.git_console.main import main
from envi.term.utils import readline_prompt
from helpers import GitRepoTestCase, silence_fd

import contextlib
import io
import os
import re
import unittest
from unittest import mock


def strip_colors(text: str) -> str:
    return re.sub(r"\033\[[0-9;]*m|[\001\002]", "", text)


class TestParseGitStatus(unittest.TestCase):

    def test_records(self) -> None:
        output = " M a.txt\0A  dir/new file.txt\0R  new.txt\0old.txt\0?? ü.txt\0UU conflict.txt\0"
        files = parse_git_status(output)

        self.assertEqual([(str(f.status), f.path, f.old_path) for f in files], [
            (" M", "a.txt", None),
            ("A ", "dir/new file.txt", None),
            ("R ", "new.txt", "old.txt"),
            ("??", "ü.txt", None),
            ("UU", "conflict.txt", None),
        ])
        self.assertEqual([f.section for f in files],
                         [Section.UNSTAGED, Section.STAGED, Section.STAGED, Section.UNTRACKED, Section.UNMERGED])

    def test_empty(self) -> None:
        self.assertEqual(parse_git_status(""), [])

    def test_malformed(self) -> None:
        for output in ("XY a.txt\0", "M\0", "R  new.txt\0"):
            with self.subTest(output=output), self.assertRaises(GitError):
                parse_git_status(output)


class TestFileStatus(unittest.TestCase):

    def test_kinds(self) -> None:
        def kinds(code: str) -> tuple[bool, bool, bool, bool]:
            status = FileStatus.of(code)
            return (status.is_staged, status.is_unstaged, status.is_untracked, status.is_unmerged)

        self.assertEqual(kinds("M "), (True, False, False, False))
        self.assertEqual(kinds("MM"), (True, True, False, False))
        self.assertEqual(kinds(" D"), (False, True, False, False))
        self.assertEqual(kinds("??"), (False, False, True, False))
        self.assertEqual(kinds("AA"), (False, False, False, True))
        self.assertEqual(kinds("DU"), (False, False, False, True))
        self.assertEqual(FileStatus.of("RM").staged, Status.RENAMED)
        with self.assertRaises(ValueError):
            FileStatus.of("Z ")


class TestReadlinePrompt(unittest.TestCase):

    def test_marks_escape_sequences(self) -> None:
        self.assertEqual(readline_prompt("\033[1mgit> \033[0m"), "\001\033[1m\002git> \001\033[0m\002")
        self.assertEqual(readline_prompt("plain"), "plain")


class TestGitConsole(GitRepoTestCase):

    def setUp(self) -> None:
        super().setUp()
        Git._project_dir_path = None  # pyright: ignore[reportPrivateUsage]
        self.addCleanup(setattr, Git, "_project_dir_path", None)

        self.write("a.txt", "one\n")
        self.write("b.txt", "one\n")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "Init.")

    def run_got(self, commands: str) -> tuple[int, str]:
        stdout = io.StringIO()
        with mock.patch("sys.stdin", io.StringIO(commands)), contextlib.redirect_stdout(stdout), silence_fd(1):
            code = main([])
        return code, strip_colors(stdout.getvalue())

    def test_list_and_add(self) -> None:
        self.write("a.txt", "two\n")
        self.write("new/dir/c.txt", "new\n")
        self.write("é.txt", "new\n")

        code, out = self.run_got("a 1\nq\n")

        self.assertEqual(code, 0)
        self.assertIn("Unstaged:\n    1. [ M] a.txt", out)
        # Untracked directories are expanded, non-ASCII names come out as they are.
        self.assertIn("Untracked:\n    2. [??] new/dir/c.txt\n    3. [??] é.txt", out)
        self.assertIn("$ git add -- a.txt", out)
        self.assertIn("Staged:\n  ▶ 1. [M ] a.txt", out)
        self.assertEqual(self.staged(), ["a.txt"])

    def test_commit_refreshes_the_list(self) -> None:
        self.write("a.txt", "two\n")
        self.write("b.txt", "two\n")

        _, out = self.run_got("a 1\nc Change a.\na 1\nq\n")

        # After the commit, file 1 is b.txt, not the committed a.txt.
        self.assertEqual(self.git("log", "-1", "--pretty=%s").strip(), "Change a.")
        self.assertEqual(self.staged(), ["b.txt"])
        self.assertIn("1) Change a.", out)

    def test_commit_message_rules(self) -> None:
        self.write("a.txt", "two\n")

        _, out = self.run_got("c No period\nc Nothing staged.\nq\n")

        self.assertIn("[ERROR] Commit message does not end with '.'", out)
        self.assertIn("[ERROR] No staged files to commit", out)

    def test_bad_arguments_do_not_crash(self) -> None:
        code, out = self.run_got("log abc\nshow 0\nshow 5\nshow zz\nfoo\n9\n?!\nq\n")

        self.assertEqual(code, 0)
        self.assertIn("[ERROR] Invalid argument: An integer number of log lines expected", out)
        self.assertIn("[ERROR] Invalid commit number 0", out)
        self.assertIn("[ERROR] There are only 1 commits", out)
        self.assertIn("[ERROR] Invalid argument 'zz'", out)
        self.assertIn("[ERROR] Unknown command 'foo'", out)
        self.assertIn("[ERROR] Invalid file number 9", out)
        self.assertIn("[ERROR] Invalid command line '?!'", out)

    def test_revert_and_reset(self) -> None:
        self.write("a.txt", "two\n")
        self.write("b.txt", "two\n")
        self.git("add", "b.txt")

        self.run_got("revert 2\nr 1\nq\n")

        with open("a.txt", encoding="utf-8") as file:
            self.assertEqual(file.read(), "one\n")
        self.assertEqual(self.staged(), [])

    def test_revert_rename(self) -> None:
        self.git("mv", "a.txt", "c.txt")

        _, out = self.run_got("q\n")
        self.assertIn("[R ] c.txt ← a.txt", out)

        self.run_got("revert 1\nq\n")
        self.assertTrue(os.path.exists("a.txt"))
        self.assertEqual(self.staged(), [])

    def test_merge_conflict(self) -> None:
        self.git("checkout", "-q", "-b", "other")
        self.write("a.txt", "other\n")
        self.git("commit", "-q", "-am", "Other.")
        self.git("checkout", "-q", "master")
        self.write("a.txt", "master\n")
        self.git("commit", "-q", "-am", "Master.")
        self.git("merge", "other", check=False)

        code, out = self.run_got("revert 1\nq\n")

        self.assertEqual(code, 0)
        self.assertIn("Unmerged:\n    1. [UU] a.txt", out)
        self.assertIn("because it has a merge conflict", out)

    def test_unpushed_count_and_amend(self) -> None:
        remote = os.path.join(self.repo, ".remote.git")
        self.git("init", "-q", "--bare", remote)
        self.git("remote", "add", "origin", remote)
        self.git("push", "-q", "origin", "master")
        for n in range(2):
            self.write("a.txt", f"{n}\n")
            self.git("commit", "-q", "-am", f"Change {n}.")

        _, out = self.run_got("amend Renamed.\nq\n")
        self.assertIn("git master 2> ", out)
        self.assertEqual(self.git("log", "-1", "--pretty=%s").strip(), "Renamed.")

        _, out = self.run_got("push\nq\n")
        self.assertIn("$ git push origin HEAD", out)
        self.assertIn("git master> ", out)

        _, out = self.run_got("amend Again.\nq\n")
        self.assertIn("already been pushed", out)

    def test_viewing_commands(self) -> None:
        self.write("a.txt", "two\n")
        self.write("b.txt", "two\n")
        self.git("add", "b.txt")

        code, out = self.run_got("d\nd 2\nD 1\ne 2\nlog\nlog 1\nshow\nshow 1\nh\nselect b.txt\ns\nq\n")

        self.assertEqual(code, 0)
        self.assertIn("[ERROR] File number argument is expected", out)
        self.assertIn("Commands (NO is a file number or path", out)
        with open("a.txt", encoding="utf-8") as file:
            self.assertEqual(file.read(), "two\nedited\n")

    def test_interactive(self) -> None:
        self.write("a.txt", "two\n")
        self.write("b.txt", "two\n")
        self.write("c.txt", "new\n")

        _, out = self.run_got("I\nx\na\ns\na\nq\n")

        self.assertIn("Unknown command 'x'", out)
        self.assertEqual(self.staged(), ["a.txt", "c.txt"])

    def test_end_of_input_in_interactive(self) -> None:
        self.write("a.txt", "two\n")
        code, _ = self.run_got("i\n")
        self.assertEqual(code, 0)

    def test_not_a_repository(self) -> None:
        os.chdir(os.path.dirname(self.repo))
        with mock.patch.dict(os.environ, {"GIT_CEILING_DIRECTORIES": os.path.dirname(os.path.dirname(self.repo))}):
            code, out = self.run_got("")
        self.assertEqual(code, 1)
        self.assertIn("is not in a git repository", out)


if __name__ == "__main__":
    unittest.main()
