from envi.app.dude.command.handler.ascii import format_ascii_art
from envi.app.symbols.ascii_art import AsciiArt, find_ascii_arts
from envi.app.symbols.keywords import match_keywords
from envi.app.symbols.unicode_symbols import UNICODE_SYMBOLS
from test_dude import run_dude

import unittest


class TestMatchKeywords(unittest.TestCase):

    def test_match(self) -> None:
        self.assertEqual(match_keywords(["ARROW", "right"], "Rightwards Arrow"), 2)
        self.assertEqual(match_keywords(["arrow"], "Rightwards Arrow"), 1)
        self.assertEqual(match_keywords(["arr"], "Rightwards Arrow"), 0)

    def test_no_match(self) -> None:
        # Each keyword must match, and only the start of a word counts.
        self.assertIsNone(match_keywords(["arrow", "left"], "Rightwards Arrow"))
        self.assertIsNone(match_keywords(["row"], "Rightwards Arrow"))


class TestDudeUnicode(unittest.TestCase):

    def test_favorites(self) -> None:
        rc, out, err = run_dude("unicode")
        self.assertEqual((rc, err), (0, ""))
        self.assertTrue(out.startswith("Smileys:\n"))
        self.assertIn("\n…   U+2026    Horizontal Ellipsis\n", out)
        for symbols in UNICODE_SYMBOLS.values():
            for symbol in symbols:
                self.assertIn(f"{symbol.char} ", out)

    def test_favorites_are_unique(self) -> None:
        chars = [symbol.char for symbols in UNICODE_SYMBOLS.values() for symbol in symbols]
        self.assertEqual(len(chars), len(set(chars)))

    def test_find_favorite(self) -> None:
        for keywords, char in ((["dots"], "…"), (["quadrant", "left"], "▘"), (["blocks", "full"], "█")):
            with self.subTest(keywords=keywords):
                rc, out, _ = run_dude("unicode", *keywords)
                self.assertEqual(rc, 0)
                self.assertEqual(out[0], char)

    def test_find_in_all_unicode(self) -> None:
        rc, out, _ = run_dude("unicode", "arrow", "right")
        self.assertEqual(rc, 0)
        self.assertEqual(out.splitlines()[0], "→   U+2192    Rightwards Arrow")

    def test_limit(self) -> None:
        _, out, err = run_dude("unicode", "arrow")
        self.assertEqual(len(out.splitlines()), 20)
        self.assertRegex(err, r"^\.\.\. and \d+ more, see --all\n$")

        _, out, err = run_dude("unicode", "--all", "arrow")
        self.assertGreater(len(out.splitlines()), 20)
        self.assertEqual(err, "")

    def test_nothing_found(self) -> None:
        self.assertEqual(run_dude("unicode", "nosuchsymbol"), (1, "", "Nothing found\n"))


class TestDudeAscii(unittest.TestCase):

    def test_all(self) -> None:
        rc, out, err = run_dude("ascii")
        self.assertEqual((rc, err), (0, ""))
        self.assertIn("Give:\n༼ つ ◕_◕ ༽つ\n", out)

    def test_find(self) -> None:
        self.assertEqual(run_dude("ascii", "hug"), (0, "Give:\n༼ つ ◕_◕ ༽つ\n", ""))
        self.assertEqual(run_dude("ascii", "nosuchart"), (1, "", "Nothing found\n"))

    def test_best_match_first(self) -> None:
        caterpillar, cat = AsciiArt("~~~", name="Caterpillar"), AsciiArt("=^.^=", name="Cat")
        self.assertEqual(find_ascii_arts(["cat"], arts=[caterpillar, cat]), [cat, caterpillar])

    def test_several_lines(self) -> None:
        art = AsciiArt("\n  /\\_/\\\n ( o.o )\n", name="Cat")
        self.assertEqual(format_ascii_art(art), "Cat:\n  /\\_/\\\n ( o.o )")


if __name__ == "__main__":
    unittest.main()
