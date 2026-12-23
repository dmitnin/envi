"""Tests of static/completion.sh, the bash side of envi.args completion, run in bash."""

import os
import subprocess
import sys
import tempfile
import unittest


REPO_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
COMPLETION_SH = os.path.join(REPO_DIR, "static", "completion.sh")

# A tool with a file argument and a choice option.
TOOL = """
import envi.args as ap
ap.ArgumentParser("tool", [ap.ArgumentDesc("FILE", ap.ArgumentType.File(glob_pattern="*.png"))], [
    ap.OptionDesc("-c,--color", ap.ArgumentType.Select({"red": (1, "Red color"), "green": 2}), default="red"),
]).parse_or_exit()
"""


class TestCompletionSh(unittest.TestCase):

    def setUp(self) -> None:
        self._temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._temp_dir.cleanup)
        self.dir = self._temp_dir.name

        self.tool = os.path.join(self.dir, "tool.py")
        with open(self.tool, "w") as f:
            f.write(TOOL)
        for name in ("a b.png", "c.png", "d.txt"):
            open(os.path.join(self.dir, name), "w").close()

    def complete(self,
                 *words: str,
                 comp_type: int = 9,
                 cword: int | None = None,
                 alias: str = "{command}") -> tuple[list[str], str, str]:
        """
        Run _envi_complete for `tool WORD...` with the cursor in word number
        cword, the last one by default. alias is the alias of tool, with
        {command} for the tool's command. Return COMPREPLY, the compopt
        options and stderr.
        """
        words_sh = " ".join(f"'{word}'" for word in ("tool", *words))
        script = f"""
            source '{COMPLETION_SH}'
            compopt() {{ printf '%s ' "$@" >> compopt.out; }}
            alias tool='{alias.format(command=f"{sys.executable} {self.tool}")}'
            COMP_WORDS=({words_sh})
            COMP_CWORD={len(words) if cword is None else cword}
            COMP_TYPE={comp_type}
            _envi_complete tool
            (( ${{#COMPREPLY[@]}} == 0 )) || printf '%s\\n' "${{COMPREPLY[@]}}"
        """
        env = dict(os.environ, PYTHONPATH=os.pathsep.join(sys.path))
        result = subprocess.run(["bash", "-c", script], cwd=self.dir, env=env,
                                capture_output=True, text=True, check=True)
        compopt_path = os.path.join(self.dir, "compopt.out")
        compopt = ""
        if os.path.exists(compopt_path):
            with open(compopt_path) as f:
                compopt = f.read().strip()
            os.remove(compopt_path)
        return (result.stdout.splitlines(), compopt, result.stderr)

    def test_files(self) -> None:
        self.assertEqual(self.complete(""), (["a b.png", "c.png"], "-o filenames", ""))
        self.assertEqual(self.complete("c"), (["c.png"], "-o filenames", ""))

    def test_choices_drop_descriptions(self) -> None:
        self.assertEqual(self.complete("--color", ""), (["red", "green"], "", ""))
        self.assertEqual(self.complete("--color", "="), (["red", "green"], "", ""))
        self.assertEqual(self.complete("--color", "=", "g"), (["green"], "", ""))

    def test_hints_on_second_tab(self) -> None:
        reply, _, stderr = self.complete("--color", "", comp_type=63)
        self.assertEqual(reply, ["red", "green"])
        self.assertIn("Red color", stderr)

    def test_nothing_falls_back_to_bash(self) -> None:
        self.assertEqual(self.complete("x"), ([], "-o default", ""))

    def test_only_words_before_cursor(self) -> None:
        # The word after the cursor isn't passed, so FILE is still to be completed.
        self.assertEqual(self.complete("c", "c.png", cword=1), (["c.png"], "-o filenames", ""))

    def test_alias_with_noglob_and_fixed_words(self) -> None:
        # Like the fuzzy_find aliases: the tool is the alias's last command, --color is given by the alias.
        alias = "set -f; _envi_noglob {command} --color green"
        self.assertEqual(self.complete("--", alias=alias), (["--help"], "", ""))
        self.assertEqual(self.complete("", alias=alias), (["a b.png", "c.png"], "-o filenames", ""))

if __name__ == "__main__":  # pragma: no cover
    unittest.main()
