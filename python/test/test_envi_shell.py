from envi.shell import Shell

import os
import subprocess
import tempfile
import unittest
from typing import TypedDict


class ShellCase(TypedDict):
    file: str        # A file name to create
    find: list[str]  # What `find .` lists then
    ls:   list[str]  # What `ls -1` lists then


class ShellQuotedCase(ShellCase):
    arg: str         # Shell.arg(file)


class TestShell(unittest.TestCase):

    def setUp(self) -> None:
        self._old_cwd = os.getcwd()
        self._temp_dir = tempfile.TemporaryDirectory()
        os.chdir(self._temp_dir.name)

    def tearDown(self) -> None:
        os.chdir(self._old_cwd)
        self._temp_dir.cleanup()

    def _find_in_current_dir(self) -> list[str]:
        return sorted(self._execute("find .").splitlines())

    def _ls_in_current_dir(self) -> list[str]:
        stdout = self._execute("ls -1")
        result = sorted(stdout.splitlines())
        return result

    def test_shell_arg_no_escaping(self):
        CASES: list[ShellCase] = [
            { "file": "a", "find": [".", "./a"], "ls": ["a"] },
            { "file": "z", "find": [".", "./z"], "ls": ["z"] },
            { "file": "A", "find": [".", "./A"], "ls": ["A"] },
            { "file": "Z", "find": [".", "./Z"], "ls": ["Z"] },
            { "file": "0", "find": [".", "./0"], "ls": ["0"] },
            { "file": "9", "find": [".", "./9"], "ls": ["9"] },
            { "file": "-", "find": [".", "./-"], "ls": ["-"] },
            { "file": "_", "find": [".", "./_"], "ls": ["_"] },
            { "file": "=", "find": [".", "./="], "ls": ["="] },
            { "file": ":", "find": [".", "./:"], "ls": [":"] },
            { "file": ",", "find": [".", "./,"], "ls": [","] },
            { "file": "+", "find": [".", "./+"], "ls": ["+"] },
            { "file": "%", "find": [".", "./%"], "ls": ["%"] },
            { "file": "@", "find": [".", "./@"], "ls": ["@"] },
            { "file": "^", "find": [".", "./^"], "ls": ["^"] },
            { "file": ".f", "find": [".", "./.f"], "ls": [] }, # dot-files are not visible by default
            { "file": "f.", "find": [".", "./f."], "ls": ["f."] },
            { "file": "./f1", "find": [".", "./f1"], "ls": ["f1"] },
            { "file": "d/f2", "find": [".", "./d", "./d/f2"], "ls": ["d"] },
            { "file": "a/b/c", "find": [".", "./a", "./a/b", "./a/b/c"], "ls": ["a"] },
            { "file": "0123456789", "find": [".", "./0123456789"], "ls": ["0123456789"] },
            { "file": "abcdefghijklmnopqrstuvwxyz", "find": [".", "./abcdefghijklmnopqrstuvwxyz"], "ls": ["abcdefghijklmnopqrstuvwxyz"] },
            { "file": "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "find": [".", "./ABCDEFGHIJKLMNOPQRSTUVWXYZ"], "ls": ["ABCDEFGHIJKLMNOPQRSTUVWXYZ"] },
        ]

        for case in CASES:
            file = case["file"]

            self.assertEqual(Shell.arg(file), file)

            self._mkpath(file)
            self._execute(f"echo TestShell > {file}")
            self.assertEqual(self._find_in_current_dir(), case["find"])
            self.assertEqual(self._ls_in_current_dir(), case["ls"])
            self._execute(f"rm {file}")
            self._rmpath(file)

    def test_shell_arg_quoted(self):
        # The reason the output of ls -1 when captured via subprocess.run() lacks the single quotes ('a and b')
        # is due to how the `ls`` command formats its output and the differences between what is displayed
        # in the terminal versus what is sent to the standard output.
        # The quoting in the terminal is a feature of the shell (or its integrated tools, like ls),
        # and it's not part of the actual output of the ls command.

        CASES: list[ShellQuotedCase] = [
            { "file": "*", "find": [".", "./*"], "ls": ["*"], "arg": "'*'" },
            { "file": "?", "find": [".", "./?"], "ls": ["?"], "arg": "'?'" },
            { "file": "[", "find": [".", "./["], "ls": ["["], "arg": "'['" },
            { "file": "]", "find": [".", "./]"], "ls": ["]"], "arg": "']'" },
            { "file": "{", "find": [".", "./{"], "ls": ["{"], "arg": "'{'" },
            { "file": "}", "find": [".", "./}"], "ls": ["}"], "arg": "'}'" },
            { "file": "|", "find": [".", "./|"], "ls": ["|"], "arg": "'|'" },
            { "file": ";", "find": [".", "./;"], "ls": [";"], "arg": "';'" },
            { "file": "&", "find": [".", "./&"], "ls": ["&"], "arg": "'&'" },
            { "file": ">", "find": [".", "./>"], "ls": [">"], "arg": "'>'" },
            { "file": "<", "find": [".", "./<"], "ls": ["<"], "arg": "'<'" },
            { "file": "~", "find": [".", "./~"], "ls": ["~"], "arg": "'~'" },
            { "file": "!", "find": [".", "./!"], "ls": ["!"], "arg": "'!'" },
            { "file": "$", "find": [".", "./$"], "ls": ["$"], "arg": "'$'" },
            { "file": "(", "find": [".", "./("], "ls": ["("], "arg": "'('" },
            { "file": ")", "find": [".", "./)"], "ls": [")"], "arg": "')'" },
            { "file": "'", "find": [".", "./'"], "ls": ["'"], "arg": "\"'\"" },
            { "file": '"', "find": [".", './"'], "ls": ['"'], "arg": "'\"'" },
            { "file": "`", "find": [".", "./`"], "ls": ["`"], "arg": "'`'" },
            { "file": "\\", "find": [".", "./\\"], "ls": ["\\"], "arg": "'\\'" },
            { "file": "A and B", "find": [".", "./A and B"], "ls": ["A and B"], "arg": "'A and B'" },
            { "file": "'A' and 'B'", "find": [".", "./'A' and 'B'"], "ls": ["'A' and 'B'"], "arg": "\"'A' and 'B'\"" },
            # Characters special inside double quotes force single quotes, as in `ls`.
            { "file": "it's $HOME", "find": [".", "./it's $HOME"], "ls": ["it's $HOME"], "arg": "'it'\\''s $HOME'" },
            { "file": "it's `x`", "find": [".", "./it's `x`"], "ls": ["it's `x`"], "arg": "'it'\\''s `x`'" },
            { "file": "it's \\x", "find": [".", "./it's \\x"], "ls": ["it's \\x"], "arg": "'it'\\''s \\x'" },
            { "file": "it's !x", "find": [".", "./it's !x"], "ls": ["it's !x"], "arg": "'it'\\''s !x'" },
            { "file": '"A" and "B"', "find": [".", './"A" and "B"'], "ls": ['"A" and "B"'], "arg": "'\"A\" and \"B\"'" },
            { "file": '\'A\' and "B"', "find": [".", './\'A\' and "B"'], "ls": ['\'A\' and "B"'], "arg": "''\\''A'\\'' and \"B\"'" },
        ]

        for case in CASES:
            file_path = case["file"]

            self.assertEqual(Shell.arg(file_path), case["arg"])

            self._mkpath(file_path)
            self._execute(f"echo TestShell > {Shell.arg(file_path)}")
            self.assertEqual(self._find_in_current_dir(), case["find"])
            self.assertEqual(self._ls_in_current_dir(), case["ls"])
            self._execute(f"rm {Shell.arg(file_path)}")
            self._rmpath(file_path)

    def _mkpath(self, file_path: str) -> None:
        if "/" in file_path:
            file_dir = file_path[:file_path.rfind("/")]
            self._execute(f"mkdir -p {file_dir}")

    def _rmpath(self, file_path: str) -> None:
        if "/" in file_path:
            index = file_path.rfind("/")
            while index >= 0:
                file_path = file_path[:index]
                index = file_path.rfind("/")
                if file_path != ".":
                    self._execute(f"rmdir {file_path}")

    # Raw execute method (`command` as-is)
    def _execute(self, command: str) -> str:
        """Runs command, checks that it succeeds, and returns its stdout."""
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, msg=f"{command}\n{result.stderr}")
        return result.stdout


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
