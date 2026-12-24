from envi.app.image_cat.ansi_palette import ANSI_PALETTE
from envi.app.image_cat.ditherer import Ditherer
from envi.app.image_cat.image.base import Image
from envi.app.image_cat.image_loader import ImageDriver, is_driver_available, load_image
from envi.app.image_cat.main import main
from envi.type.color import Color
from envi.type.color_palette import ColorDistance

import contextlib
import io
import os
import re
import tempfile
import unittest
from unittest import mock


_ESCAPE = re.compile(r"\033\[[0-9;]*m")


@unittest.skipUnless(is_driver_available(ImageDriver.PILLOW), "Pillow is not installed")
class TestImageCat(unittest.TestCase):

    def setUp(self) -> None:
        from PIL import Image as PILImage, ImageDraw

        self._temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._temp_dir.cleanup)
        self.image_path = os.path.join(self._temp_dir.name, "test.png")

        # 20×10: red and blue halves, a half-transparent green bar, a transparent corner.
        image = PILImage.new("RGBA", (20, 10), (255, 0, 0, 255))
        draw = ImageDraw.Draw(image)
        draw.rectangle([10, 0, 19, 9], fill=(0, 0, 255, 255))
        draw.rectangle([0, 4, 19, 5], fill=(0, 255, 0, 128))
        draw.rectangle([0, 0, 1, 1], fill=(0, 0, 0, 0))
        image.save(self.image_path)

        load_image.cache_clear()
        # A 40×20 terminal: the image fits as it is.
        env = mock.patch.dict(os.environ, {"COLUMNS": "40", "LINES": "20", "COLORTERM": "truecolor"})
        env.start()
        self.addCleanup(env.stop)

    def run_icat(self, *args: str) -> tuple[int, str, str]:
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            try:
                code = main(list(args))
            except SystemExit as e:
                # The exit status Python gives: None is 0, a message is 1
                code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
        return (code, stdout.getvalue(), stderr.getvalue())

    def image_lines(self, output: str) -> list[str]:
        """The rendered lines, without the header and the blank lines around."""
        return output.splitlines()[2:-1]

    def test_palettes(self) -> None:
        for palette in ("truecolor", "256", "ansi", "trueansi", "nocolor"):
            for dithering in ("none", "2x2", "4x4", "random"):
                with self.subTest(palette=palette, dithering=dithering):
                    code, out, err = self.run_icat(self.image_path, "-p", palette, "-d", dithering)
                    self.assertEqual((code, err), (0, ""))
                    self.assertTrue(out.startswith("Image: 20 ⨯ 10, File Size: "))
                    lines = self.image_lines(out)
                    self.assertEqual(len(lines), 5)
                    for line in lines:
                        self.assertEqual(len(_ESCAPE.sub("", line)), 20)

    def test_truecolor_pixels(self) -> None:
        _, out, _ = self.run_icat(self.image_path, "-p", "truecolor")
        first = self.image_lines(out)[0]
        # The transparent corner shows the white background; red and blue beside it.
        self.assertTrue(first.startswith("\033[48;2;255;255;255m\033[38;2;255;255;255m▄"))
        self.assertIn("\033[48;2;255;0;0m\033[38;2;255;0;0m▄", first)
        self.assertTrue(first.endswith("\033[48;2;0;0;255m\033[38;2;0;0;255m▄\033[0m"))

    def test_black_white(self) -> None:
        _, out, _ = self.run_icat(self.image_path, "-bw")
        self.assertEqual(self.image_lines(out)[-1], "█" * 20)
        _, out, _ = self.run_icat(self.image_path, "-p", "no", "--inverted")
        self.assertEqual(self.image_lines(out)[-1], " " * 20)

    def test_grayscale(self) -> None:
        _, out, _ = self.run_icat(self.image_path, "-gs", "-p", "ansi")
        codes = set(_ESCAPE.findall(out)) - {"\033[0m"}
        self.assertTrue(codes <= {"\033[30m", "\033[90m", "\033[37m", "\033[97m",
                                  "\033[40m", "\033[100m", "\033[47m", "\033[107m"}, codes)

    def test_preset_fits_terminal(self) -> None:
        code, out, _ = self.run_icat(self.image_path, "--preset", "all")
        self.assertEqual(code, 0)
        lines = self.image_lines(out)
        # 4 columns: (40 - 3 × 2) // 4 = 8 characters wide each, so the 20×10 image shrinks
        # to 8×4 pixels, 2 lines. 3 rows of them, with a blank line between rows.
        self.assertEqual(len(lines), 3 * 2 + 2)
        self.assertEqual(lines[2], "")
        self.assertEqual(len(_ESCAPE.sub("", lines[0])), 4 * 8 + 3 * 2)

    @unittest.skipUnless(is_driver_available(ImageDriver.OPENCV), "OpenCV is not installed")
    def test_drivers_agree(self) -> None:
        _, pillow, _ = self.run_icat(self.image_path, "-p", "256", "--driver", "pillow")
        _, opencv, _ = self.run_icat(self.image_path, "-p", "256", "--driver", "opencv")
        self.assertEqual(pillow, opencv)

    def test_errors(self) -> None:
        code, _, err = self.run_icat(os.path.join(self._temp_dir.name, "missing.png"))
        self.assertEqual(code, 1)
        self.assertIn("No such file or directory", err)

        not_image = os.path.join(self._temp_dir.name, "text.png")
        with open(not_image, "w") as f:
            f.write("not an image")
        code, _, err = self.run_icat(not_image)
        self.assertEqual(code, 1)
        self.assertTrue(err.startswith("icat: "))

        code, _, err = self.run_icat("--palette", "bogus", self.image_path)
        self.assertEqual(code, 2)

    def test_no_driver(self) -> None:
        with mock.patch("envi.app.image_cat.image_loader.is_driver_available", return_value=False):
            code, _, err = self.run_icat(self.image_path)
            self.assertEqual(code, 1)
            self.assertIn("pip install pillow", err)

    def test_16_bit_gray(self) -> None:
        from PIL import Image as PILImage

        path = os.path.join(self._temp_dir.name, "gray16.png")
        PILImage.new("I;16", (4, 2), 0x8000).save(path)
        image = load_image(path, ImageDriver.PILLOW)
        self.assertAlmostEqual(image.get_pixel(0, 0).red, 128 / 255)


class TestImageParts(unittest.TestCase):

    def test_fit_size(self) -> None:
        self.assertEqual(Image.fit_size(100, 50, None, None), (100, 50))
        self.assertEqual(Image.fit_size(100, 50, 200, 200), (100, 50))
        self.assertEqual(Image.fit_size(100, 50, 40, None), (40, 20))
        self.assertEqual(Image.fit_size(100, 50, 100, 10), (20, 10))
        self.assertEqual(Image.fit_size(1000, 1, 10, 10), (10, 1))

    def test_ditherers(self) -> None:
        one = Ditherer.CHECK_1X1.value()
        self.assertEqual([one.dither(0, 0, v) for v in (0.0, 0.4, 0.6, 1.0)], [0, 0, 1, 1])

        two = Ditherer.CHECK_2X2.value()
        self.assertEqual([two.dither(x, 0, 0.5) for x in range(4)], [0, 1, 0, 1])

        four = Ditherer.CHECK_4X4.value()
        quarter = [four.dither(x, y, 0.75) for x in range(2) for y in range(2)]
        self.assertEqual(sorted(quarter), [0, 1, 1, 1])

    def test_ansi_palette_nearest(self) -> None:
        nearest = ANSI_PALETTE.find_nearest_indexes(Color.of("#ff0000"), ColorDistance.TAXICAB, n=2)
        self.assertEqual([index for index, _ in nearest], [1, 9])
        self.assertEqual(ANSI_PALETTE.find_nearest_indexes(Color.of("#ffffff"), ColorDistance.HSV)[0][0], 15)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
