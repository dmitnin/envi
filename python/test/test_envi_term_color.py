from envi.term.color import TermColor, TermColorLayer
from envi.term.colors import BOLD, RESET, term_color
from envi.term.mode.ansi import TermModeAnsi
from envi.term.mode.indexed256 import TermModeIndexed256
from envi.term.mode.truecolor import TermModeTruecolor
from envi.type.color import Color
from envi.type.color_palette import ColorDistance

import unittest


class TestTermColor(unittest.TestCase):

    def test_constants(self) -> None:
        self.assertEqual(str(RESET), "\033[0m")
        self.assertEqual(str(BOLD), "\033[1m")

    def test_add(self) -> None:
        self.assertEqual(str(BOLD + RESET), "\033[1m\033[0m")
        self.assertIsInstance(BOLD + RESET, TermColor)
        self.assertEqual(BOLD + "x", "\033[1mx")
        self.assertEqual("x" + BOLD, "x\033[1m")
        self.assertIs(BOLD + None, BOLD)

    def test_call_reapplies_after_inner_reset(self) -> None:
        self.assertEqual(BOLD("a\033[0mb"), "\033[1ma\033[0m\033[1mb\033[0m")

    def test_term_color_is_truecolor(self) -> None:
        self.assertEqual(str(term_color("#ff8000")), "\033[38;2;255;128;0m")
        self.assertEqual(
            str(TermModeTruecolor.of_color("#000000", TermColorLayer.BACKGROUND)),
            "\033[48;2;0;0;0m",
        )
        self.assertEqual(
            str(TermModeTruecolor.of_color(Color.of("#102030"), layer=TermColorLayer.FOREGROUND)),
            "\033[38;2;16;32;48m",
        )

    def test_ansi(self) -> None:
        self.assertEqual(TermModeAnsi.of_index(1, TermColorLayer.FOREGROUND).value, "\033[31m")
        self.assertEqual(TermModeAnsi.of_index(15, TermColorLayer.BACKGROUND).value, "\033[107m")
        self.assertEqual(TermModeAnsi.of_grayscale(1, TermColorLayer.BACKGROUND).value, "\033[100m")
        with self.assertRaises(ValueError):
            TermModeAnsi.of_code(256)

    def test_indexed256(self) -> None:
        self.assertEqual(TermModeIndexed256.of_color(Color.of("#ff0000"), TermColorLayer.FOREGROUND).value, "\033[38;5;196m")
        self.assertEqual(TermModeIndexed256.of_color(Color.of("#000000"), TermColorLayer.BACKGROUND).value, "\033[48;5;0m")


class TestColor(unittest.TestCase):

    def test_of(self) -> None:
        self.assertEqual(Color.of("#ff0000").to_rgba(), (1.0, 0.0, 0.0, 1.0))
        self.assertEqual(Color.of("#00000080").alpha, 128 / 255)
        with self.assertRaises(ValueError):
            Color.of("red")

    def test_blend(self) -> None:
        half_white = Color(red=1.0, green=1.0, blue=1.0, alpha=0.5)
        black = Color.of("#000000")
        self.assertEqual(half_white.blend(black), Color(red=0.5, green=0.5, blue=0.5, alpha=1.0))
        self.assertIs(Color.of("#ff000000").blend(black), black)

    def test_distances(self) -> None:
        black, white = Color.of("#000000"), Color.of("#ffffff")
        self.assertEqual(ColorDistance.TAXICAB.value.calc(black, white), 3.0)
        self.assertEqual(ColorDistance.CHESSBOARD.value.calc(black, white), 1.0)
        self.assertAlmostEqual(ColorDistance.EUCLIDEAN.value.calc(black, white), 3 ** 0.5)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
