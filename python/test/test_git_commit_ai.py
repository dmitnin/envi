import git_commit_ai
from helpers import GitRepoTestCase

import contextlib
import io
import os
import subprocess
import unittest
from unittest import mock


def claude_answer(stdout: str, returncode: int = 0, stderr: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(args=["claude"], returncode=returncode, stdout=stdout, stderr=stderr)


class TestGitCommitAi(GitRepoTestCase):
    # The arguments of the last `claude` call, set by run_main()
    claude_call: tuple[list[str], dict[str, object]]

    def setUp(self) -> None:
        super().setUp()
        self.write("calc.py", "def add(a, b):\n    return a + b\n")

    def run_main(self, answer: subprocess.CompletedProcess[str], chosen: str | None) -> tuple[int, str, str]:
        """
        main() with `claude` answering `answer` and the picker choosing `chosen`.
        """
        real_run = subprocess.run

        def run(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
            if args[0] == "claude":
                self.claude_call = (args, kwargs)
                return answer
            return real_run(args, **kwargs)  # type: ignore[call-overload, no-any-return]

        stdout, stderr = io.StringIO(), io.StringIO()
        with mock.patch.object(git_commit_ai.subprocess, "run", side_effect=run), \
                mock.patch.object(git_commit_ai.shutil, "which", return_value="/usr/bin/claude"), \
                mock.patch.object(git_commit_ai, "pick_message", return_value=chosen), \
                contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = git_commit_ai.main([])
        return code, stdout.getvalue(), stderr.getvalue()

    def test_commit(self) -> None:
        self.git("add", "calc.py")
        history_file = os.path.join(self.repo, "history")
        with mock.patch.dict(os.environ, {git_commit_ai.HISTORY_FILE_ENV: history_file}):
            code, out, _ = self.run_main(claude_answer("1. Add file calc.py.\n2. Add function add().\n"),
                                         chosen="Add function add().")

        self.assertEqual(code, 0)
        self.assertIn("Committing: Add function add().", out)
        self.assertEqual(self.git("log", "--format=%s"), "Add function add().\n")
        with open(history_file) as file:
            self.assertEqual(file.read(), "git commit -m 'Add function add().'\n")

        # No tools, no saved session, the prompt with the diff on stdin.
        args, kwargs = self.claude_call
        self.assertEqual(args, ["claude", "-p", "--model", "haiku", "--no-session-persistence", "--tools", ""])
        self.assertIn("+def add(a, b):", str(kwargs["input"]))

    def test_nothing_staged(self) -> None:
        self.assertEqual(self.run_main(claude_answer(""), chosen=None)[:2], (1, "No staged changes.\n"))

    def test_aborted(self) -> None:
        self.git("add", "calc.py")
        code, out, _ = self.run_main(claude_answer("1. Add file calc.py.\n"), chosen=None)
        self.assertEqual(code, 1)
        self.assertTrue(out.endswith("Aborted.\n"))
        self.assertEqual(self.git("log", check=False), "")

    def test_errors(self) -> None:
        self.git("add", "calc.py")
        code, _, err = self.run_main(claude_answer("", returncode=1, stderr="Not logged in"), chosen=None)
        self.assertEqual((code, err), (1, "git_commit_ai: claude failed: Not logged in\n"))

        code, out, _ = self.run_main(claude_answer("\n"), chosen=None)
        self.assertEqual(code, 1)
        self.assertTrue(out.endswith("No commit messages generated.\n"))

        os.chdir("/")
        code, _, err = self.run_main(claude_answer(""), chosen=None)
        self.assertEqual(code, 1)
        self.assertIn("git_commit_ai: ", err)

    def test_parse_messages(self) -> None:
        self.assertEqual(git_commit_ai.parse_messages("1. Add X.\n\n  2.  Fix Y.\nRemove Z.\n"),
                         ["Add X.", "Fix Y.", "Remove Z."])


class TestPrompt(unittest.TestCase):

    def test_build_prompt(self) -> None:
        self.assertIn("write 5 alternative commit messages", git_commit_ai.build_prompt("DIFF", 5))
        prompt = git_commit_ai.build_prompt("DIFF", 1)
        self.assertIn("write the single most suitable commit message.", prompt)
        self.assertTrue(prompt.endswith("\n\nDIFF"))


if __name__ == "__main__":
    unittest.main()
