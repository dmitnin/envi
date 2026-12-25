from envi.app.dude.commands import DUDE
from envi.app.dude.main import main
from envi.args.argument_parser import EXIT_USAGE

import contextlib
import io
import re
import unittest


_ESCAPE = re.compile(r"\033\[[0-9;]*m")


def run_dude(*argv: str) -> tuple[int, str, str]:
    """Exit code, stdout and stderr of dude ARGV..."""
    stdout, stderr = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        try:
            rc = main(list(argv))
        except SystemExit as e:
            rc = e.code if isinstance(e.code, int) else 1
    return rc, stdout.getvalue(), stderr.getvalue()


def complete(words: list[str]) -> list[str]:
    """The completions without descriptions."""
    return [line.split("\t")[0] for line in DUDE.complete("dude", words)]


class TestDude(unittest.TestCase):

    def test_help(self) -> None:
        rc, out, err = run_dude("--help")
        self.assertEqual((rc, err), (0, ""))
        self.assertTrue(out.startswith("Usage: dude COMMAND [ARGS...]\n"))
        self.assertIn("\n  setup    Re-apply settings that get reset\n  term     Terminal colors\n", out)

    def test_group_help(self) -> None:
        rc, out, _ = run_dude("term", "--help")
        self.assertEqual(rc, 0)
        self.assertTrue(out.startswith("Usage: dude term COMMAND [ARGS...]\n"))
        self.assertIn("\n  colors   ", out)
        self.assertIn("\n  palette  ", out)
        self.assertIn("Run 'dude term COMMAND --help'", out)

    def test_group_without_command(self) -> None:
        rc, out, err = run_dude("term")
        self.assertEqual((rc, out), (EXIT_USAGE, ""))
        self.assertTrue(err.startswith("Usage: dude term COMMAND"))

    def test_no_command(self) -> None:
        rc, out, err = run_dude()
        self.assertEqual((rc, out), (EXIT_USAGE, ""))
        self.assertTrue(err.startswith("Usage: dude"))

    def test_unknown_command(self) -> None:
        self.assertEqual(
            run_dude("bogus"),
            (EXIT_USAGE, "", "dude: Unknown command 'bogus'\nTry 'dude --help'.\n"),
        )
        self.assertEqual(
            run_dude("term", "bogus"),
            (EXIT_USAGE, "", "dude term: Unknown command 'bogus'\nTry 'dude term --help'.\n"),
        )

    def test_command_help(self) -> None:
        rc, out, _ = run_dude("term", "colors", "-h")
        self.assertEqual(rc, 0)
        self.assertTrue(out.startswith("Usage: dude term colors [OPTIONS] TABLE\n"))

    def test_command_error(self) -> None:
        rc, out, err = run_dude("term", "colors", "bogus")
        self.assertEqual((rc, out), (EXIT_USAGE, ""))
        self.assertIn("dude term colors: Invalid TABLE 'bogus'", err)

    def test_term_colors(self) -> None:
        for table, escape in (("ansi", "\033[1m001"), ("fg256", "\033[38;5;200m200"), ("bg256", "\033[48;5;7m007")):
            with self.subTest(table=table):
                rc, out, _ = run_dude("term", "colors", table)
                self.assertEqual(rc, 0)
                self.assertIn(escape, out)
                lines = _ESCAPE.sub("", out).splitlines()
                self.assertEqual(len(lines), 16)
                self.assertEqual(lines[0].split(), [f"{code:03d}" for code in range(16)])

    def test_term_palette(self) -> None:
        rc, out, _ = run_dude("term", "palette", "#ff0000", "#00ff00")
        self.assertEqual(rc, 0)
        lines = _ESCAPE.sub("", out).splitlines()
        # Assumed, real, blank, the distances' header, one line per color.
        self.assertEqual(len(lines), 6)
        self.assertEqual(lines[0], "Assumed: " + "████" * 16)
        self.assertIn("CHESSBOARD", lines[3])
        self.assertEqual(lines[4], "████ --> " + " | ".join(["████" * 4] * 4))
        # By every distance, the nearest ANSI color to pure red is red, #c01c28 or bright #f66151.
        red, bright_red = "\033[38;2;192;28;40m████", "\033[38;2;246;97;81m████"
        for column in out.splitlines()[4].split(" --> ")[1].split(" | "):
            self.assertTrue(column.startswith((red, bright_red)), column)

    def test_term_palette_default_colors(self) -> None:
        rc, out, _ = run_dude("term", "palette")
        self.assertEqual(rc, 0)
        self.assertEqual(len(out.splitlines()), 4 + 16)

    def test_term_palette_bad_color(self) -> None:
        rc, _, err = run_dude("term", "palette", "red")
        self.assertEqual(rc, EXIT_USAGE)
        self.assertIn("Invalid COLOR 'red'", err)


class TestDudeCompletion(unittest.TestCase):

    def test_command_names(self) -> None:
        self.assertEqual(complete([""]), ["setup", "term", "unicode", "ascii"])
        self.assertEqual(complete(["t"]), ["term"])
        self.assertEqual(complete(["x"]), [])
        self.assertEqual(complete(["term", ""]), ["colors", "palette"])
        self.assertEqual(complete(["term", "p"]), ["palette"])
        self.assertEqual(complete(["term", "-"]), ["--help"])

    def test_help_option(self) -> None:
        self.assertEqual(complete(["-"]), ["--help"])
        self.assertEqual(complete(["-h"]), ["-h"])

    def test_command_arguments(self) -> None:
        self.assertEqual(complete(["term", "colors", ""]), ["ansi", "fg256", "bg256"])
        self.assertEqual(complete(["term", "colors", "b"]), ["bg256"])
        self.assertEqual(complete(["term", "colors", "--h"]), ["--help"])

    def test_unknown_command(self) -> None:
        self.assertEqual(complete(["bogus", ""]), [])
        self.assertEqual(complete(["term", "bogus", ""]), [])

    def test_complete_option(self) -> None:
        rc, out, _ = run_dude("--COMPLETE", "term", "colors", "f")
        self.assertEqual((rc, out), (0, "fg256\t256 foreground colors, ESC[38;5;Nm\n"))


if __name__ == "__main__":
    unittest.main()
