from envi.args.argument_type import FILE_NAMES_MARKER
import envi.args as ap

import contextlib
import io
import os
import tempfile
import unittest
from collections.abc import Generator
from typing import Any


@contextlib.contextmanager
def chdir_temp(paths: list[str]) -> Generator[str]:
    """A temporary current directory with the given files; a path ending in "/" is a directory."""
    old_cwd = os.getcwd()
    with tempfile.TemporaryDirectory() as temp_dir:
        for path in paths:
            full = os.path.join(temp_dir, path)
            os.makedirs(os.path.dirname(full) if not path.endswith("/") else full, exist_ok=True)
            if not path.endswith("/"):
                open(full, "w").close()
        os.chdir(temp_dir)
        try:
            yield temp_dir
        finally:
            os.chdir(old_cwd)


class TestArgsParse(unittest.TestCase):

    def setUp(self) -> None:
        self.parser = ap.ArgumentParser(
            program   = "tool",
            arguments = [ap.ArgumentDesc(name="FILE_PATH", type_=ap.ArgumentType.File(), desc="A file")],
            options   = [
                ap.OptionDesc(name="-n,--count", type_=ap.ArgumentType.Integer, default="1", desc="How many"),
                ap.OptionDesc(name="-t,--type", type_=ap.ArgumentType.Select({"jpeg,jpg": ("J", "JPEG"), "png": "P"}),
                              default=None),
                ap.OptionDesc(name="-I,--include", type_=ap.ArgumentType.String, default=None, multiple=True),
                ap.OptionDesc(name="-ab,--all-bits", type_=ap.ArgumentType.Flag, desc="A flag"),
                ap.OptionDesc(name="--dry-run", type_=ap.ArgumentType.Flag),
            ],
        )

    def parse(self, *argv: str) -> dict[str, Any]:
        return vars(self.parser.parse(list(argv)))

    def assertError(self, argv: list[str], message: str) -> None:
        with self.assertRaises(ap.ArgumentError) as cm:
            self.parser.parse(argv)
        self.assertEqual(str(cm.exception), message)

    def test_defaults(self) -> None:
        self.assertEqual(
            self.parse("a.txt"),
            {"file_path": "a.txt", "count": 1, "type": None, "include": None,
             "all_bits": False, "dry_run": False, "help": False},
        )

    def test_values(self) -> None:
        args = self.parse("-n", "3", "--type=jpg", "-Ix", "--include", "y", "-ab", "--dry-run", "a.txt")
        self.assertEqual(args["count"], 3)
        self.assertEqual(args["type"], "J")
        self.assertEqual(args["include"], ["x", "y"])
        self.assertTrue(args["all_bits"])
        self.assertTrue(args["dry_run"])
        self.assertEqual(self.parse("-n5", "a")["count"], 5)

    def test_double_dash(self) -> None:
        self.assertEqual(self.parse("--", "-a.txt")["file_path"], "-a.txt")
        self.assertEqual(self.parse("-")["file_path"], "-")

    def test_errors(self) -> None:
        self.assertError([], "Missing FILE_PATH")
        self.assertError(["a", "b"], "Unexpected argument 'b'")
        self.assertError(["--bogus", "a"], "Unknown option --bogus")
        self.assertError(["a", "-n"], "Missing value of option -n")
        self.assertError(["a", "-n", "x"], "Invalid value of -n 'x': an integer is expected")
        self.assertError(["a", "--type", "gif"], "Invalid value of --type 'gif': one of jpeg, png is expected")
        self.assertError(["a", "--dry-run", "--dry-run"], "Option --dry-run is given more than once")
        self.assertError([""], "Invalid FILE_PATH '': a file path is expected")

    def test_help_skips_checks(self) -> None:
        self.assertTrue(self.parse("--help")["help"])
        self.assertTrue(self.parse("-h", "--bogus", "a", "b")["help"])

    def test_required_option(self) -> None:
        parser = ap.ArgumentParser("tool", [], [ap.OptionDesc("--name", ap.ArgumentType.String)])
        with self.assertRaises(ap.ArgumentError):
            parser.parse([])
        self.assertEqual(parser.parse(["--name", "x"]).name, "x")

    def test_multiple_argument(self) -> None:
        parser = ap.ArgumentParser("tool", [
            ap.ArgumentDesc("COMMAND", ap.ArgumentType.String),
            ap.ArgumentDesc("FILES", ap.ArgumentType.String, multiple=True, default=None),
        ], [])
        self.assertEqual(parser.parse(["run", "a", "b"]).files, ["a", "b"])
        self.assertIsNone(parser.parse(["run"]).files)

    def test_bad_descriptions(self) -> None:
        with self.assertRaises(ValueError):
            ap.OptionDesc("-x", ap.ArgumentType.Flag)
        with self.assertRaises(ValueError):
            ap.OptionDesc("--x", ap.ArgumentType.Flag, multiple=True)
        with self.assertRaises(ValueError):
            ap.ArgumentParser("tool", [], [ap.OptionDesc("-x,--a", ap.ArgumentType.Flag),
                                           ap.OptionDesc("-x,--b", ap.ArgumentType.Flag)])
        with self.assertRaises(ValueError):
            ap.ArgumentType.Select({"a,b": 1, "b": 2})
        with self.assertRaises(ValueError):
            ap.ArgumentParser("tool", [ap.ArgumentDesc("A", ap.ArgumentType.String, multiple=True),
                                       ap.ArgumentDesc("B", ap.ArgumentType.String)], [])

    def test_own_h_option_keeps_long_help(self) -> None:
        parser = ap.ArgumentParser("tool", [], [ap.OptionDesc("-h,--height", ap.ArgumentType.Integer, default="1")])
        option = parser.get_option("--help")
        assert option is not None
        self.assertEqual(option.names, ["--help"])

    def test_types(self) -> None:
        self.assertEqual(ap.ArgumentType.Float.cast("1.5"), 1.5)
        self.assertEqual(ap.ArgumentType.Char.cast("x"), "x")
        for type_, value in ((ap.ArgumentType.Float, "x"), (ap.ArgumentType.Char, "xy"),
                             (ap.ArgumentType.Directory(), "")):
            with self.assertRaises(ValueError):
                type_.cast(value)

    def test_help(self) -> None:
        help_text = self.parser.help()
        self.assertTrue(help_text.startswith("Usage: tool [OPTIONS] FILE_PATH\n"))
        self.assertIn("  -n, --count N        How many (default: 1)\n", help_text)
        self.assertIn("                         jpeg, jpg  JPEG\n", help_text)
        self.assertIn("  --dry-run\n", help_text)

    def test_parse_or_exit(self) -> None:
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as cm:
                self.parser.parse_or_exit(["--help"])
            self.assertEqual(cm.exception.code, 0)
            self.assertIn("Usage: tool", stdout.getvalue())

            with self.assertRaises(SystemExit) as cm:
                self.parser.parse_or_exit([])
            self.assertEqual(cm.exception.code, 2)
            self.assertEqual(stderr.getvalue(), "tool: Missing FILE_PATH\nTry 'tool --help'.\n")

            stdout.truncate(0)
            stdout.seek(0)
            with self.assertRaises(SystemExit) as cm:
                self.parser.parse_or_exit(["--COMPLETE", "--dr"])
            self.assertEqual(cm.exception.code, 0)
            self.assertEqual(stdout.getvalue(), "--dry-run\n")

            # Words before --COMPLETE, e.g. from an alias, count as typed: --dry-run isn't offered twice.
            stdout.truncate(0)
            stdout.seek(0)
            with self.assertRaises(SystemExit) as cm:
                self.parser.parse_or_exit(["--dry-run", "--COMPLETE", "--dr"])
            self.assertEqual(cm.exception.code, 0)
            self.assertEqual(stdout.getvalue(), "")

        self.assertEqual(self.parser.parse_or_exit(["a"]).file_path, "a")


class TestArgsCompletion(unittest.TestCase):

    def setUp(self) -> None:
        self.parser = ap.ArgumentParser(
            program   = "tool",
            arguments = [],
            options   = [
                ap.OptionDesc(name="-s,--source", type_=ap.ArgumentType.String, desc="Path to a source file"),
                ap.OptionDesc(name="-d,--dest", type_=ap.ArgumentType.String, desc="Path to a destination file"),
                ap.OptionDesc(
                    name  = "-t,--type",
                    type_ = ap.ArgumentType.Select({"jpeg,jpg": ("J", "JPEG image"), "jfif": "F", "png": "P"}),
                    desc  = "File type",
                ),
                ap.OptionDesc(name="-D,--delete", type_=ap.ArgumentType.Flag, desc="Delete the source after operation"),
            ],
        )

    def assertComplete(self, words: list[str], names: list[str]) -> None:
        """names are option names; the expected lines add their descriptions."""
        expected: list[str] = []
        for name in names:
            option = self.parser.get_option(name)
            expected.append(f"{name}\t{option.desc}" if option is not None else name)
        self.assertEqual(self.parser.complete(words), expected)

    def test_options(self) -> None:
        all_options = ["--source", "--dest", "--type", "--delete", "--help"]
        self.assertComplete([], [])
        self.assertComplete([""], all_options)
        self.assertComplete(["-"], all_options)
        self.assertComplete(["--"], all_options)
        self.assertComplete(["--s"], ["--source"])
        self.assertComplete(["--source"], ["--source"])
        self.assertComplete(["--d"], ["--dest", "--delete"])
        self.assertComplete(["-D"], ["-D"])
        self.assertComplete(["--dest", "DEST", "--d"], ["--delete"])
        self.assertComplete(["--dest", "DEST", "--delete", ""], ["--source", "--type", "--help"])

    def test_option_values(self) -> None:
        self.assertEqual(self.parser.complete(["--type", ""]), ["jpeg\tJPEG image", "jfif", "png"])
        self.assertEqual(self.parser.complete(["--type", "j"]), ["jpeg\tJPEG image", "jfif"])
        self.assertEqual(self.parser.complete(["-t", "jp"]), ["jpeg\tJPEG image"])
        # Bash splits "--type=jp" into "--type", "=", "jp".
        self.assertEqual(self.parser.complete(["--type", "="]), ["jpeg\tJPEG image", "jfif", "png"])
        self.assertEqual(self.parser.complete(["--type", "=", "p"]), ["png"])
        self.assertEqual(self.parser.complete(["--source", ""]), [])

    def test_files(self) -> None:
        parser = ap.ArgumentParser("tool", [
            ap.ArgumentDesc("IMAGE", ap.ArgumentType.File(glob_pattern="*.png", skip_dirs={"skip"})),
            ap.ArgumentDesc("DIR", ap.ArgumentType.Directory()),
        ], [])
        paths = ["a.png", "b.txt", "only/deep/c.png", "empty/x.txt", "skip/d.png", ".hidden/e.png",
                 "dirs/one/", "dirs/two/"]
        with chdir_temp(paths):
            self.assertEqual(parser.complete([""]), [FILE_NAMES_MARKER, "only", "a.png"])
            # A lone directory is opened right away.
            self.assertEqual(parser.complete(["o"]), [FILE_NAMES_MARKER, "only/deep/c.png"])
            self.assertEqual(parser.complete(["."]), [FILE_NAMES_MARKER, ".", "..", ".hidden"])
            self.assertEqual(parser.complete(["x"]), [])
            self.assertEqual(parser.complete(["nowhere/"]), [])
            # The second argument is a directory.
            self.assertEqual(parser.complete(["a.png", "dirs/"]), [FILE_NAMES_MARKER, "dirs/one", "dirs/two"])

    def test_file_scan_limit(self) -> None:
        completer = ap.ArgumentType.File(glob_pattern="*.png", max_scanned_entries=1)
        with chdir_temp(["a/x.txt", "a/y.txt", "b/c.png"]):
            # Only one directory gets looked into; the other one may hold a match, so it stays.
            self.assertEqual(len(completer.complete("")), 3)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
