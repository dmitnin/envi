import check_clang_format

import contextlib
import io
import os
import tempfile
import unittest


class TestCheckLines(unittest.TestCase):

    def assert_ok(self, text: str) -> None:
        check_clang_format.check_lines(text.splitlines(), "f.cpp")

    def assert_error(self, text: str, message: str) -> None:
        with self.assertRaises(check_clang_format.DirectiveError) as context:
            check_clang_format.check_lines(text.splitlines(), "f.cpp")
        self.assertIn(message, str(context.exception))

    def test_no_directives(self) -> None:
        self.assert_ok("int x;\n")

    def test_paired(self) -> None:
        self.assert_ok("// clang-format off\nint  x;\n  //clang-format on\n// clang-format off\n// clang-format on \n")

    def test_on_without_off(self) -> None:
        self.assert_error("// clang-format on\n", "f.cpp:1 - Unexpected")

    def test_off_twice(self) -> None:
        self.assert_error("// clang-format off\n\n// clang-format off\n", "f.cpp:3 - Unexpected")

    def test_unclosed(self) -> None:
        self.assert_error("x\n// clang-format off\ny\n", "f.cpp:2 - Unclosed")

    def test_unknown_command(self) -> None:
        self.assert_error("// clang-format maybe\n", "f.cpp:1 - Unknown clang-format command 'maybe'")

    def test_malformed(self) -> None:
        self.assert_error("int x;  // clang-format off\n", "f.cpp:1 - Malformed")


class TestMain(unittest.TestCase):

    def setUp(self) -> None:
        self._temp_dir = tempfile.TemporaryDirectory()
        self._dir = self._temp_dir.name

    def tearDown(self) -> None:
        self._temp_dir.cleanup()

    def write(self, name: str, text: str) -> str:
        path = os.path.join(self._dir, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            file.write(text)
        return path

    def run_main(self, *args: str) -> tuple[int, str, str]:
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = check_clang_format.main(list(args))
        return code, stdout.getvalue(), stderr.getvalue()

    def test_directory(self) -> None:
        self.write("a.cpp", "// clang-format off\n// clang-format on\n")
        self.write("sub/b.h", "// clang-format off\n")
        self.write("notes.txt", "// clang-format off\n")

        code, out, err = self.run_main(self._dir)

        self.assertEqual(code, 1)
        self.assertEqual(out, "Checked 2 files: 1 error\n")
        self.assertIn("b.h:1 - Unclosed", err)

    def test_single_file(self) -> None:
        path = self.write("a.cc", "int x;\n")

        code, out, err = self.run_main(path)

        self.assertEqual((code, out, err), (0, "Checked 1 file: 0 errors\n", ""))

    def test_unreadable_file(self) -> None:
        path = self.write("a.c", "")
        with open(path, "wb") as file:
            file.write(b"\xff\xfe// clang-format off\n")

        code, _, err = self.run_main(path)

        self.assertEqual(code, 1)
        self.assertIn("Can't read", err)


if __name__ == "__main__":
    unittest.main()
