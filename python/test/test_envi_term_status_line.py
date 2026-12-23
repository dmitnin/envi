from envi.term.label import FitPolicy, Label
from envi.term.progress_bar.ascii import ProgressBarAscii
from envi.term.status_line import StatusLine
from envi.term.string_utils import Alignment, align_string

import builtins
import contextlib
import io
import unittest
from unittest import mock


class TestLabel(unittest.TestCase):

    def test_align(self) -> None:
        self.assertEqual(align_string("ab", 5, Alignment.LEFT), "ab   ")
        self.assertEqual(align_string("ab", 5, Alignment.RIGHT), "   ab")
        self.assertEqual(align_string("ab", 5, Alignment.CENTER), "  ab ")

    def test_fit(self) -> None:
        self.assertEqual(Label(5, "abcdefgh").render(), "abcd…")
        self.assertEqual(Label(5, "abcdefgh", fit_policy=FitPolicy.TRIM_HEAD).render(), "…efgh")
        self.assertEqual(Label(5, "abcdefgh", fit_policy=FitPolicy.TRIM_BOTH).render(), "…cde…")
        self.assertEqual(Label(5, "ab", alignment=Alignment.RIGHT).render(), "   ab")
        with self.assertRaises(ValueError):
            Label(1, fit_policy=FitPolicy.TRIM_BOTH)


class TestProgressBar(unittest.TestCase):

    def test_render_fits_length(self) -> None:
        for length in (1, 3, 6, 12, 30):
            for total, count in ((0, 0), (10, 0), (10, 5), (10, 10), (12345678, 2345678)):
                with self.subTest(length=length, total=total, count=count):
                    bar = ProgressBarAscii(length=length, total=total, count=count)
                    self.assertEqual(len(bar.render()), length)

    def test_render(self) -> None:
        self.assertEqual(ProgressBarAscii(length=20, total=4, count=2).render(), "▓▓▓▓▓▓░░░░░░ 50% 2/4")
        self.assertEqual(ProgressBarAscii(length=8, total=4, count=2).render(), "▓▓░░ 2/4")
        self.assertEqual(ProgressBarAscii(length=4, total=4, count=2).render(), "▓░ 2")  # A bar and the count beat count/total alone
        self.assertEqual(ProgressBarAscii(length=5, total=0).progress, 0.0)

    def test_update(self) -> None:
        bar = ProgressBarAscii(length=10)
        bar.update(total=5, count=1)
        bar.update(total_inc=5, count_inc=2)
        self.assertEqual((bar.total, bar.count), (10, 3))


class TestStatusLine(unittest.TestCase):

    def test_prints_above_the_line(self) -> None:
        stdout = io.StringIO()
        orig_print = builtins.print
        with contextlib.redirect_stdout(stdout), mock.patch("envi.term.status_line.get_terminal_column_count", return_value=41):
            status_line = StatusLine(message="start", progress_total=2)
            print("found")
            status_line.update(message="next", progress_count=1)
            status_line.finish()
        self.assertIs(builtins.print, orig_print)

        # Each redraw clears the line first; "found" is printed on a clear line, then the line comes back.
        out = stdout.getvalue()
        self.assertTrue(out.startswith("start"), out)
        self.assertIn("\r\033[Kfound\nstart", out)
        self.assertIn("\r\033[Knext", out)
        self.assertTrue(out.endswith("\r\033[K"), out)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
