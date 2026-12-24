from envi.app.fuzzy_find.algorithm import Subsequence, find_shortest_subsequence, split_by_regex_matches
from envi.app.fuzzy_find.command.find import CommandFind
from envi.app.fuzzy_find.command.replace import CommandReplace
from envi.app.fuzzy_find.command.scan_arguments import ScanArguments
from envi.app.fuzzy_find.command.scan_pattern.fuzzy import ScanPatternFuzzy
from envi.app.fuzzy_find.command.scan_pattern.regex import ScanPatternRegex
from envi.app.fuzzy_find.command.vim import CommandVim
from envi.app.fuzzy_find.config import Config
from envi.app.fuzzy_find.directory.scan_cache import DirectoryScanCache
from envi.app.fuzzy_find.directory.scan_input import DirectoryScanInput
from envi.app.fuzzy_find.directory.scan_progress import DirectoryScanProgress
from envi.app.fuzzy_find.directory.scanner import DirectoryScanner
from envi.app.fuzzy_find.file_path.matched import MatchedFilePath
from envi.app.fuzzy_find.file_path.matcher_fuzzy import FilePathMatcherFuzzy
from envi.app.fuzzy_find.grep.options import GrepOptions
from envi.app.fuzzy_find.grep.pattern import GrepPattern
from envi.app.fuzzy_find.main import build_argument_parser, format_size, main
from envi.app.fuzzy_find.utils import normalize_dir_path, split_string

import contextlib
import io
import os
import re
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


_ESCAPE = re.compile(r"\033\[[0-9;]*m")

PYTHON_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUZZY_FIND_PATH = os.path.join(PYTHON_DIR, "fuzzy_find.py")
PYTHON_PATH = os.pathsep.join([PYTHON_DIR, os.path.join(PYTHON_DIR, "src")])

# No user's settings: no cache, nothing skipped, no debug output.
_CLEAN_ENV = {name: value for name, value in os.environ.items() if not name.startswith("ENVI_FFIND_")}


class FuzzyFindTestCase(unittest.TestCase):
    """Runs fuzzy_find in a temporary directory tree."""

    FILES = {
        "lib/python/envi/arg_parser.py": "import os\nclass ArgParser:\n    pass\n",
        "src/app/main.py":               'def main():\n    print("don\'t")\n',
        "docs/readme.md":                "hello world\n-v is not an option\n",
        "docs/logo.png":                 "\x89PNG",
        ".git/config":                   "[core]\n",
    }

    def setUp(self) -> None:
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        self.dir = temp_dir.name

        for path, content in self.FILES.items():
            self.write(path, content)

        old_cwd = os.getcwd()
        os.chdir(self.dir)
        self.addCleanup(os.chdir, old_cwd)

        patcher = mock.patch.dict(os.environ, _CLEAN_ENV, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def write(self, path: str, content: str) -> None:
        full_path = os.path.join(self.dir, path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w", newline="") as f:
            f.write(content)

    def read(self, path: str) -> str:
        with open(os.path.join(self.dir, path), newline="") as f:
            return f.read()

    def run_ff(self, *argv: str, stdin: str = "") -> tuple[int, str, str]:
        """Exit code, stdout without colors, and stderr. stdout isn't a terminal, as in a pipe."""
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr), \
             mock.patch("sys.stdin", io.StringIO(stdin)):
            try:
                rc = main(list(argv))
            except SystemExit as e:
                rc = e.code if isinstance(e.code, int) else 1
        return rc, _ESCAPE.sub("", stdout.getvalue()), stderr.getvalue()

    def lines(self, *argv: str) -> list[str]:
        rc, out, err = self.run_ff(*argv)
        self.assertEqual((rc, err), (0, ""))
        return out.splitlines()


class TestFind(FuzzyFindTestCase):

    def test_all(self) -> None:
        self.assertEqual(self.lines("--skip", ".git"), [
            "./docs/", "./docs/logo.png", "./docs/readme.md",
            "./lib/", "./lib/python/", "./lib/python/envi/", "./lib/python/envi/arg_parser.py",
            "./src/", "./src/app/", "./src/app/main.py",
        ])

    def test_fuzzy_best_first(self) -> None:
        # A match in the file name beats one across directories.
        self.assertEqual(self.lines("ap"), ["./src/app/", "./lib/python/envi/arg_parser.py", "./src/app/main.py"])

    def test_glob_and_file_class(self) -> None:
        expected = ["./lib/python/envi/arg_parser.py", "./src/app/main.py"]
        self.assertEqual(self.lines("*.py"), expected)
        self.assertEqual(self.lines("PY"), expected)

    def test_dir_and_pattern_in_either_order(self) -> None:
        self.assertEqual(self.lines("lib", "arg"), ["lib/python/envi/arg_parser.py"])
        self.assertEqual(self.lines("arg", "lib/"), ["lib/python/envi/arg_parser.py"])
        self.assertEqual(self.lines("lib"), ["lib/python/", "lib/python/envi/", "lib/python/envi/arg_parser.py"])

    def test_root_dir_has_one_slash(self) -> None:
        self.assertEqual(normalize_dir_path("/"), "/")
        args = build_argument_parser().parse([])
        command = CommandFind(
            config=Config(args=args),
            args=args,
            words=["/"],
            after_separator=None,
        )
        self.assertEqual(command.scan_dir_prefix, "/")

    def test_command_applies_its_own_text_need(self) -> None:
        # The same Config for both: CommandVim itself leaves out directories and binary files.
        args = build_argument_parser().parse(["--skip", ".git"])
        config = Config(args=args)

        def found(command_class: type[CommandFind] | type[CommandVim]) -> list[str]:
            command = command_class(config=config, args=args, words=[], after_separator=None)
            return [matched.file_path for matched in command._scan_and_match()]  # pyright: ignore[reportPrivateUsage]

        self.assertIn("docs/logo.png", found(CommandFind))
        self.assertIn("lib/python", found(CommandFind))
        self.assertEqual(found(CommandVim), ["docs/readme.md", "lib/python/envi/arg_parser.py", "src/app/main.py"])

    def test_smart_case(self) -> None:
        self.write("docs/README.md", "")
        self.assertEqual(self.lines("argp"), ["./lib/python/envi/arg_parser.py"])
        self.assertEqual(self.lines("ArgP"), [])                          # Uppercase: case-sensitive
        self.assertEqual(self.lines("READ"), ["./docs/README.md"])           # Not a file class: fuzzy
        self.assertEqual(self.lines("RMd"), ["./docs/README.md"])
        self.assertEqual(self.lines("readm"), ["./docs/README.md", "./docs/readme.md"])
        self.assertEqual(self.lines("*.MD"), [])
        self.assertEqual(self.lines("R*.md"), ["./docs/README.md"])
        self.assertEqual(self.lines("r*.md"), ["./docs/README.md", "./docs/readme.md"])

    def test_reader_quits_early(self) -> None:
        # More output than a pipe holds, so that writing fails once `head` has gone.
        for i in range(3000):
            self.write(f"many/file_with_a_long_name_{i:05}.txt", "")
        process = subprocess.Popen(
            [sys.executable, FUZZY_FIND_PATH, "many"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={**_CLEAN_ENV, "PYTHONPATH": PYTHON_PATH},
        )
        assert process.stdout is not None and process.stderr is not None
        process.stdout.readline()
        process.stdout.close()
        self.assertEqual(process.wait(), 141)
        self.assertEqual(process.stderr.read(), b"")

    def test_pattern_marks(self) -> None:
        self.assertEqual(self.lines("/ma"), ["./src/app/main.py"])  # File names only
        self.assertEqual(self.lines("py/"), ["./lib/python/"])     # Directories only

    def test_filters(self) -> None:
        self.assertEqual(self.lines("-f", "-n", "2", "--skip", ".git"), ["./docs/logo.png", "./docs/readme.md"])
        self.assertEqual(self.lines("-d", "doc"), ["./docs/"])
        self.assertEqual(self.lines("-I", "*.md:*.png"), ["./docs/logo.png", "./docs/readme.md"])
        self.assertEqual(self.lines("-E", "PY", "-E", "*.png", "-f", "--skip", ".git"), ["./docs/readme.md"])
        self.assertNotIn("./docs/logo.png", self.lines("--text"))

    def test_env_settings(self) -> None:
        with mock.patch.dict(os.environ, {"ENVI_FFIND_SKIP_SUBDIRS": ".git:lib", "ENVI_FFIND_EXCLUDE_GLOBS": "*.png"}):
            self.assertEqual(self.lines("-f"), ["./docs/readme.md", "./src/app/main.py"])
            self.assertIn("./.git/config", self.lines("-f", "--all"))

    def test_many_patterns(self) -> None:
        self.write("lib/python/envi/test_arg_parser.py", "")
        self.write("lib/python/envi/arg_parser.md", "")
        # All must match, in any order, with DIR anywhere.
        self.assertEqual(self.lines("arg", "PY", "lib"), ["lib/python/envi/arg_parser.py", "lib/python/envi/test_arg_parser.py"])
        self.assertEqual(self.lines("lib", "test", "arg"), ["lib/python/envi/test_arg_parser.py"])
        self.assertEqual(self.lines("arg", "*.md"), ["./lib/python/envi/arg_parser.md"])
        self.assertEqual(self.lines("PY", "test_*"), ["./lib/python/envi/test_arg_parser.py"])
        self.assertEqual(self.lines("PY", "*.md"), [])
        self.assertEqual(self.lines("x", "y"), [])
        # Each fuzzy pattern with its own marks and case.
        self.assertEqual(self.lines("/test", "envi"), ["./lib/python/envi/test_arg_parser.py"])
        self.assertEqual(self.lines("-f", "python", "envi"), [])  # Neither reaches a file name
        self.assertEqual(self.lines("Arg", "py"), [])
        self.assertEqual(self.lines("py/", "lib"), ["lib/python/"])
        # The best match of both patterns first; all their characters highlighted.
        self.assertEqual(self.lines("ap", "envi")[:2], ["./lib/python/envi/arg_parser.md", "./lib/python/envi/arg_parser.py"])
        path = "envi/test_arg_parser.py"
        matches = [FilePathMatcherFuzzy(pattern).try_match(path) for pattern in ("tes", "py")]
        combined = MatchedFilePath.combined([match for match in matches if match is not None])
        self.assertEqual(combined.colorized_file_path(color="<"), "envi/<tes\033[0mt_arg_parser.<py\033[0m")
        self.assertEqual(combined.distance, (2, 3))

    def test_errors(self) -> None:
        # Wrong arguments: exit code 2, the command's usage only.
        self.assertEqual(self.run_ff("-c", "replace", "a"), (2, "", (
            "fuzzy_find: Command `replace` requires at least two arguments (match and replacement)\n"
            "Arguments: [DIR] [PATTERN...] MATCH REPLACEMENT\n"
            "           [DIR] [PATTERN...] -- MATCH REPLACEMENT\n"
            "Try 'fuzzy_find --help'.\n"
        )))
        self.assertEqual(self.run_ff("-f", "-d")[0], 1)
        with mock.patch.dict(os.environ, {"ENVI_FFIND_CACHE_MIN_ENTRIES": "many"}):
            self.assertIn("Integer is expected", self.run_ff()[2])

        rc, _, err = self.run_ff("-c", "bogus")
        self.assertEqual(rc, 2)
        self.assertIn("Invalid value of -c 'bogus'", err)

    def test_help(self) -> None:
        rc, out, _ = self.run_ff("--help")
        self.assertEqual(rc, 0)
        self.assertIn("  grep, grepvim  GREP_PATTERN [DIR] [PATTERN...]\n                 [DIR] [PATTERN...] -- GREP_PATTERN...\n", out)
        self.assertIn("File classes: CPP, PY|PYTHON, ", out)
        self.assertIn("  find, vim      [DIR] [PATTERN...]\n", out)

    def test_complete_after_alias_words(self) -> None:
        # As the ff alias calls it: "-c find" first, then --COMPLETE.
        rc, out, _ = self.run_ff("-c", "find", "--COMPLETE", "--dir")
        self.assertEqual((rc, out), (0, "--directories\tMatch subdirectories only (no regular files)\n"))
        rc, out, _ = self.run_ff("-c", "find", "--COMPLETE", "-c")
        self.assertEqual(out, "")  # -c is given already


class TestScanCache(FuzzyFindTestCase):

    def test_cached_scan(self) -> None:
        cache_dir = os.path.join(self.dir, "cache")
        with mock.patch.dict(os.environ, {"ENVI_FFIND_CACHE_DIR": cache_dir, "ENVI_FFIND_SKIP_SUBDIRS": "cache"}):
            first = self.lines("-f")
            self.assertEqual(len(os.listdir(cache_dir)), 1)

            # A new file isn't seen until the cached scan is invalidated.
            self.write("new.txt", "")
            self.assertEqual(self.lines("-f"), first)
            self.assertIn("./new.txt", self.lines("-f", "-x"))
            self.assertIn("./new.txt", self.lines("-f", "-C"))

    def test_cache_info_and_clear(self) -> None:
        cache_dir = os.path.join(self.dir, "cache")
        with mock.patch.dict(os.environ, {"ENVI_FFIND_CACHE_DIR": cache_dir, "ENVI_FFIND_SKIP_SUBDIRS": "cache"}):
            self.lines("-f")
            self.lines("src")
            self.write("cache/notes.txt", "not a cached scan\n")

            rc, out, _ = self.run_ff("--cache-info")
            self.assertEqual(rc, 0)
            self.assertRegex(out, rf"^Cache directory: {re.escape(cache_dir)}\nCached scans:    2, [0-9.]+ (B|KiB)\n$")

            self.assertEqual(self.run_ff("--clear-cache"), (0, f"Removed 2 cached scans from {cache_dir}\n", ""))
            self.assertEqual(os.listdir(cache_dir), ["notes.txt"])
            self.assertEqual(self.run_ff("--cache-info")[1], f"Cache directory: {cache_dir}\nCached scans:    0, 0 B\n")

        self.assertEqual(self.run_ff("--clear-cache"), (1, "", "fuzzy_find: Caching is off: ENVI_FFIND_CACHE_DIR is not set\n"))

    def test_format_size(self) -> None:
        self.assertEqual([format_size(n) for n in (0, 1023, 1536, 11 * 1024 ** 2 + 400 * 1024, 3 * 1024 ** 4)],
                         ["0 B", "1023 B", "1.5 KiB", "11.4 MiB", "3072.0 GiB"])

    def test_key_has_device_and_inode(self) -> None:
        cache = DirectoryScanCache(os.path.join(self.dir, "cache"), None, None, None)
        name = cache._get_cache_file_name(DirectoryScanInput(dir_path=self.dir, skip_subdirs=[]))  # pyright: ignore[reportPrivateUsage]
        st = os.stat(self.dir)
        self.assertTrue(name.startswith(f"{st.st_dev}-{st.st_ino}-"), name)


class TestScanProgress(FuzzyFindTestCase):

    def test_scanner_reports_each_directory(self) -> None:
        calls: list[tuple[str, int, int]] = []

        def on_progress(dir_path: str, scanned_count: int, found_count: int) -> None:
            calls.append((dir_path, scanned_count, found_count))

        DirectoryScanner(on_progress=on_progress).scan(
            scan_input=DirectoryScanInput(dir_path=".", skip_subdirs=[".git"]),
        )
        # Each directory once, before it's listed; its subdirectories are found before any is scanned.
        self.assertEqual(sorted(path for path, _, _ in calls),
                         [".", "./docs", "./lib", "./lib/python", "./lib/python/envi", "./src", "./src/app"])
        self.assertEqual(calls[0], (".", 0, 1))
        self.assertEqual([scanned for _, scanned, _ in calls], list(range(7)))
        self.assertEqual(calls[1][2], 4)  # ., docs, lib, src
        self.assertEqual(calls[-1][2], 7)

    def test_shown_only_after_delay(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout), mock.patch("envi.term.status_line.get_terminal_column_count", return_value=80):
            fast = DirectoryScanProgress(delay=60)
            fast.update("./a", 1, 2)
            fast.finish()
            self.assertEqual(stdout.getvalue(), "")

            slow = DirectoryScanProgress(delay=0, interval=60)
            slow.update("./a", 1, 2)
            slow.update("./b", 2, 3)  # Within the interval: not redrawn
            slow.finish()
        self.assertIn("Scanning ./a", stdout.getvalue())
        self.assertNotIn("./b", stdout.getvalue())
        self.assertTrue(stdout.getvalue().endswith("\r\033[K"))

    def test_not_shown_when_piped(self) -> None:
        with mock.patch("envi.app.fuzzy_find.command.base.DirectoryScanProgress") as progress:
            self.lines()  # run_ff's stdout is not a terminal
        progress.assert_not_called()


class TestGrep(FuzzyFindTestCase):

    def test_grep_pattern_first(self) -> None:
        self.assertEqual(self.lines("-c", "grep", "hello"), ["./docs/readme.md:1:hello world"])
        self.assertEqual(self.lines("-c", "grep", "hello", "docs"), ["docs/readme.md:1:hello world"])
        self.assertEqual(self.lines("-c", "grep", "class", "PY"), ["./lib/python/envi/arg_parser.py:2:class ArgParser:"])

    def test_grep_patterns_after_separator(self) -> None:
        self.assertEqual(self.lines("-c", "grep", "--", "class", "Parser"), ["./lib/python/envi/arg_parser.py:2:class ArgParser:"])
        self.assertEqual(self.lines("-c", "grep", "src", "--", "print", "~nothing"), ['src/app/main.py:2:    print("don\'t")'])
        self.assertEqual(self.lines("-c", "grep", "--", "print", "^don"), [])

    def test_quotes_and_dashes_in_patterns(self) -> None:
        self.assertEqual(self.lines("-c", "grep", "don't"), ['./src/app/main.py:2:    print("don\'t")'])
        self.assertEqual(self.lines("-c", "grep", "--", "-v is"), ["./docs/readme.md:2:-v is not an option"])

    def test_whole_words_and_case(self) -> None:
        self.assertEqual(self.lines("-c", "grep", "--", "[Arg]"), [])
        self.assertEqual(self.lines("-c", "grep", "-w", "ArgParser"), ["./lib/python/envi/arg_parser.py:2:class ArgParser:"])
        self.assertEqual(self.lines("-c", "grep", "-i", "HELLO"), ["./docs/readme.md:1:hello world"])
        self.assertEqual(self.lines("-c", "grep", "--", "Arg*er"), ["./lib/python/envi/arg_parser.py:2:class ArgParser:"])

    def test_warns_when_nothing_found_and_the_grep_pattern_is_a_directory(self) -> None:
        # The words in the wrong order: the directory "docs" is taken as the grep pattern
        code, out, err = self.run_ff("-c", "grep", "docs", "hello", "MD")
        self.assertEqual((code, out), (0, ""))
        self.assertEqual(err, "Nothing found, did you mean `grepf hello docs MD`?\n")

        # Nothing found either, but the grep pattern isn't a directory, comes after "--", or is the only word
        for argv in (["zzz", "docs"], ["docs", "--", "zzz"], ["docs"]):
            code, out, err = self.run_ff("-c", "grep", *argv)
            self.assertEqual((code, out, err), (0, "", ""), argv)

        # Found: no warning, though the grep pattern is a directory
        self.write("src/notes.txt", "see docs\n")
        code, out, err = self.run_ff("-c", "grep", "docs", "notes")
        self.assertEqual((out, err), ("./src/notes.txt:1:see docs\n", ""))

    def test_binary_and_non_utf8_skipped(self) -> None:
        # grep -I: a binary file, or one that isn't UTF-8 in a UTF-8 locale, gives no "Binary file" line.
        with open(os.path.join(self.dir, "docs/latin1.txt"), "wb") as f:
            f.write("caf\xe9 hello\n".encode("latin-1"))
        with open(os.path.join(self.dir, "docs/data.dat"), "wb") as f:
            f.write(b"hello\x00\n")
        self.assertEqual(self.lines("-c", "grep", "hello", "docs"), ["docs/readme.md:1:hello world"])

    def test_errors(self) -> None:
        self.assertEqual(self.run_ff("-c", "grep")[2], (
            "fuzzy_find: Command `grep` requires at least one argument\n"
            "Arguments: GREP_PATTERN [DIR] [PATTERN...]\n"
            "           [DIR] [PATTERN...] -- GREP_PATTERN...\n"
            "Try 'fuzzy_find --help'.\n"
        ))
        self.assertIn("requires at least one grep pattern", self.run_ff("-c", "grep", "--")[2])
        # More words: more PATTERNs, not more grep patterns.
        self.assertEqual(self.lines("-c", "grep", "class", "lib", "arg", "PY"), ["lib/python/envi/arg_parser.py:2:class ArgParser:"])

    def test_grepvim_quit(self) -> None:
        # Two files match: the question comes, "q" quits without running vim.
        with mock.patch("envi.app.fuzzy_find.command.utils.subprocess") as subprocess:
            rc, out, _ = self.run_ff("-c", "grepvim", "--", "*", stdin="q\n")
        self.assertEqual(rc, 0)
        self.assertIn("2) ./docs/readme.md\n       1:hello world\n", out)
        subprocess.run.assert_not_called()

    def test_grepvim_opens_vim_at_line(self) -> None:
        with mock.patch("envi.app.fuzzy_find.command.utils.subprocess") as subprocess:
            self.run_ff("-c", "grepvim", "class")
        subprocess.run.assert_called_once_with(["vim", "./lib/python/envi/arg_parser.py", "+2"])


class TestVim(FuzzyFindTestCase):

    def test_vim_choice(self) -> None:
        with mock.patch("envi.app.fuzzy_find.command.utils.subprocess") as subprocess:
            rc, out, _ = self.run_ff("-c", "vim", "PY", stdin="x\n9\n2\n")
        self.assertEqual(rc, 0)
        self.assertIn("Dude, a numeric option!", out)
        self.assertIn("Dude, an option from 1 to 2", out)
        subprocess.run.assert_called_once_with(["vim", "./src/app/main.py"])

    def test_vim_all_and_eof(self) -> None:
        with mock.patch("envi.app.fuzzy_find.command.utils.subprocess") as subprocess:
            self.run_ff("-c", "vim", "PY", stdin="a\n")
            subprocess.run.assert_called_once_with(["vim", "-p", "./lib/python/envi/arg_parser.py", "./src/app/main.py"])
            subprocess.run.reset_mock()
            self.assertEqual(self.run_ff("-c", "vim", "PY", stdin="")[0], 0)  # Ctrl+D
            subprocess.run.assert_not_called()


class TestReplace(FuzzyFindTestCase):

    def test_replace(self) -> None:
        self.write("src/app/run.sh", "echo old\r\nold again, old\r\n")
        os.chmod(os.path.join(self.dir, "src/app/run.sh"), 0o755)

        rc, out, _ = self.run_ff("-c", "replace", "src", "--", "old", "new", stdin="y\n")
        self.assertEqual(rc, 0)
        self.assertEqual(out, (
            "src/app/run.sh\n"
            "     1 - echo old\n"
            "     1 + echo new\n"
            "     2 - old again, old\n"
            "     2 + new again, new\n"
            "\n"
            "Replace 3 matches in 1 file? [y/N] "
        ))
        self.assertEqual(self.read("src/app/run.sh"), "echo new\r\nnew again, new\r\n")
        self.assertTrue(os.stat(os.path.join(self.dir, "src/app/run.sh")).st_mode & stat.S_IXUSR)
        self.assertEqual(sorted(os.listdir(os.path.join(self.dir, "src/app"))), ["main.py", "run.sh"])

    def test_changing_parts_inverted(self) -> None:
        self.write("src/app/main.py", "foo = foo(1)\n")
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout), mock.patch("sys.stdin", io.StringIO("n\n")):
            main(["--color", "always", "-c", "replace", "src", "foo", "bazz"])

        R, G, I, X = "\033[31m", "\033[32m", "\033[7m", "\033[0m"
        self.assertIn(f"{R}     1 - {I}foo{X}{R} = {I}foo{X}{R}(1){X}\n", stdout.getvalue())
        self.assertIn(f"{G}     1 + {I}bazz{X}{G} = {I}bazz{X}{G}(1){X}\n", stdout.getvalue())

    def test_nothing_changed_without_yes(self) -> None:
        for answer in ("", "\n", "n\n", "yep\n"):  # Ctrl+D, Enter, no, anything else
            with self.subTest(answer=answer):
                rc, out, _ = self.run_ff("-c", "replace", "hello", "bye", stdin=answer)
                self.assertEqual(rc, 0)
                self.assertIn("Replace 1 match in 1 file? [y/N] ", out)
                self.assertTrue(out.endswith("Nothing was changed\n"), out)
                self.assertEqual(self.read("docs/readme.md"), "hello world\n-v is not an option\n")

    def test_no_match(self) -> None:
        self.assertEqual(self.run_ff("-c", "replace", "nowhere", "x", stdin="y\n")[1], "No 'nowhere' found\n")

    def test_temp_name_taken(self) -> None:
        self.write("docs/readme.md.1", "")
        self.write("docs/readme.md.2", "")
        self.run_ff("-c", "replace", "readme", "hello", "bye", stdin="yes\n")
        self.assertEqual(self.read("docs/readme.md"), "bye world\n-v is not an option\n")
        self.assertEqual(self.read("docs/readme.md.2"), "")

    def test_file_not_utf8_is_left_alone(self) -> None:
        latin1_path = os.path.join(self.dir, "docs/latin1.txt")
        with open(latin1_path, "wb") as f:
            f.write(b"caf\xe9 bye\n")

        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            self.assertIsNone(CommandReplace.file_changes(latin1_path, "bye", "x"))
            CommandReplace.file_replace(latin1_path, "bye", "x")
        self.assertIn(f"File '{latin1_path}' is skipped", stdout.getvalue())
        self.assertIn(f"File '{latin1_path}' was not changed", stdout.getvalue())
        self.assertEqual(open(latin1_path, "rb").read(), b"caf\xe9 bye\n")
        self.assertEqual(sorted(os.listdir(os.path.dirname(latin1_path))), ["latin1.txt", "logo.png", "readme.md"])

    def test_errors(self) -> None:
        self.assertIn("requires at least two arguments", self.run_ff("-c", "replace", "a")[2])
        self.assertIn("requires a match and a replacement", self.run_ff("-c", "replace", "--", "a")[2])


class TestGit(FuzzyFindTestCase):

    def git(self, *args: str) -> None:
        subprocess.run(["git", *args], check=True, capture_output=True)

    def setUp(self) -> None:
        super().setUp()
        self.git("init", "-q")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "init")
        self.write("old name.py", "a\n")
        self.write("docs/gone.md", "b\n")
        self.write(".gitignore", "*.png\n")
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "files")

        self.git("mv", "old name.py", "new name.py")         # Renamed, with a space
        self.git("rm", "-q", "docs/gone.md")                  # Deleted: left out
        self.write("docs/readme.md", "hello again\n")       # Modified
        self.write("src/app/new.py", "x\n")                 # Untracked, in a new directory

    def test_changed_files(self) -> None:
        # Committed and unchanged, ignored (*.png) and deleted files are left out.
        self.assertEqual(self.lines("GIT"), ["./docs/readme.md", "./new name.py", "./src/app/new.py"])

    def test_dir_and_filters(self) -> None:
        self.assertEqual(self.lines("src", "GIT"), ["src/app/new.py"])
        os.chdir("src")
        self.assertEqual(self.lines("..", "GIT", "-I", "*.md"), ["../docs/readme.md"])
        self.assertEqual(self.lines("-d", "GIT"), [])
        self.assertEqual(self.lines("-c", "grep", "x", "GIT"), ["./app/new.py:1:x"])

    def test_errors(self) -> None:
        self.assertIn("can only be a PATTERN", self.run_ff("-E", "GIT")[2])
        with tempfile.TemporaryDirectory() as not_a_repo:
            self.assertIn("is not in a git repository", self.run_ff(not_a_repo, "GIT")[2])


class TestParts(unittest.TestCase):

    def test_scan_arguments(self) -> None:
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as d2:
            scan_arguments = ScanArguments(["ua", d, "PY", "/test", d2, "*.py", "GIT", "READ"])
            self.assertEqual(scan_arguments.dir_path, d)  # The first directory only
            self.assertTrue(scan_arguments.from_git)
            self.assertEqual(
                [(type(pattern).__name__, pattern.text) for pattern in scan_arguments.patterns],
                [("ScanPatternFuzzy", "ua"), ("ScanPatternRegex", "PY"), ("ScanPatternFuzzy", "test"),
                 ("ScanPatternFuzzy", d2.strip("/")), ("ScanPatternRegex", "*.py"), ("ScanPatternFuzzy", "READ")],
            )

            # "/" is the root directory; once DIR is set, it's an empty pattern, left out.
            scan_arguments = ScanArguments(["/", "/", "//"])
            self.assertEqual((scan_arguments.dir_path, scan_arguments.patterns), ("/", []))

    def test_scan_patterns(self) -> None:
        fuzzy = ScanPatternFuzzy("/abc")
        self.assertEqual((fuzzy.text, fuzzy.file_name_only, fuzzy.directories_only, fuzzy.ignore_case), ("abc", True, False, True))
        fuzzy = ScanPatternFuzzy("Abc/")
        self.assertEqual((fuzzy.text, fuzzy.file_name_only, fuzzy.directories_only, fuzzy.ignore_case), ("Abc", False, True, False))

        regex = ScanPatternRegex("*.MD")
        self.assertFalse(regex.ignore_case)
        self.assertIsNone(regex.build_matcher().try_match("docs/readme.md"))
        match = regex.build_matcher().try_match("docs/README.MD")
        assert match is not None
        self.assertEqual((match.subsequence.indexes, match.distance), (list(range(5, 14)), (0, 0)))  # The whole name, no rank

        match = ScanPatternRegex("PY").build_matcher().try_match("src/app.py")
        assert match is not None
        self.assertEqual(match.subsequence.indexes, [7, 8, 9])  # Only what matched: ".py"
        self.assertLess(regex.MATCH_COST, fuzzy.MATCH_COST)

    def test_utils(self) -> None:
        self.assertEqual(split_string("a::b:", ":"), ["a", "b"])
        self.assertEqual(split_string(None, ":"), [])
        self.assertEqual(normalize_dir_path("a//b/./c/"), "a/b/c")
        self.assertEqual(normalize_dir_path("./"), ".")

    def test_subsequence(self) -> None:
        subsequence = find_shortest_subsequence("lib/arg_parser.py", "py", end_index=len("arg_parser.py"))
        assert subsequence is not None
        self.assertEqual(subsequence.indexes, [15, 16])
        self.assertEqual(Subsequence([1, 2, 4]).colorize("abcde", "<"), "a<bc\033[0md<e\033[0m")
        self.assertEqual(Subsequence.combined([Subsequence([3, 5]), Subsequence([1, 3]), Subsequence()]).indexes, [1, 3, 5])
        with self.assertRaises(ValueError):
            Subsequence([2, 1])

    def test_split_by_regex_matches(self) -> None:
        regexes = [re.compile("bc"), re.compile("cd")]
        self.assertEqual(split_by_regex_matches("abcde", regexes), [("a", 0), ("b", 1), ("c", 2), ("d", 1), ("e", 0)])

    def test_grep_pattern_marks(self) -> None:
        options = GrepOptions(ignore_case=False, whole_words=False)
        self.assertEqual(GrepPattern("~a", options).to_grep_args(), ["-v", "-F", "-e", "a"])
        self.assertEqual(GrepPattern("[a]", options).to_grep_args(), ["-w", "-F", "-e", "a"])
        self.assertEqual(GrepPattern("a*b", options).to_grep_args(), ["-P", "-e", "a.*?b"])


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
