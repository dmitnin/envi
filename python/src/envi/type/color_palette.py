from envi.type.color import Color

import math
from collections.abc import Iterator
from dataclasses import dataclass
from enum import Enum


def _zip_colors(lhs: Color, rhs: Color) -> Iterator[tuple[float, float]]:
    return zip(lhs.to_rgb(), rhs.to_rgb())


class ColorDistanceChessboard:
    @classmethod
    def calc(cls, lhs: Color, rhs: Color) -> float:
        return max(abs(c1 - c2) for c1, c2 in _zip_colors(lhs, rhs))


class ColorDistanceTaxicab:
    @classmethod
    def calc(cls, lhs: Color, rhs: Color) -> float:
        return sum(abs(c1 - c2) for c1, c2 in _zip_colors(lhs, rhs))


class ColorDistanceEuclidean:
    @classmethod
    def calc(cls, lhs: Color, rhs: Color) -> float:
        return math.sqrt(sum((c1 - c2) ** 2 for c1, c2 in _zip_colors(lhs, rhs)))


@dataclass
class ColorHSV:
    """Hue, saturation and value, each from 0.0 to 1.0. Gray colors get hue 0.0."""

    hue:        float
    saturation: float
    value:      float

    @classmethod
    def of_color(cls, color: Color) -> "ColorHSV":
        c_max = max(color.red, color.green, color.blue)
        c_min = min(color.red, color.green, color.blue)
        delta = c_max - c_min

        def calc_hue() -> float:
            if delta == 0.0:
                return 0.0
            if c_max == color.red:
                h = (color.green - color.blue) / delta  # [-1.0 .. 1.0]
                return (h % 6.0) / 6.0                  # Python's % is true modulo, not remainder: -1.0 % 6.0 == 5.0
            if c_max == color.green:
                h = (color.blue - color.red) / delta
                return (h + 2.0) / 6.0
            h = (color.red - color.green) / delta
            return (h + 4.0) / 6.0

        return ColorHSV(
            hue        = calc_hue(),
            saturation = (delta / c_max if c_max != 0.0 else 0.0),
            value      = c_max,
        )


class ColorDistanceHsv:
    """Weighs hue 4 times more than saturation and value. Hue wraps around."""

    @classmethod
    def calc(cls, lhs: Color, rhs: Color) -> float:
        hsv1 = ColorHSV.of_color(lhs)
        hsv2 = ColorHSV.of_color(rhs)
        hue_diff = abs(hsv1.hue - hsv2.hue)

        return (
            4.0 * min(hue_diff, 1.0 - hue_diff) +
            1.0 * abs(hsv1.saturation - hsv2.saturation) +
            1.0 * abs(hsv1.value - hsv2.value)
        )


class ColorDistance(Enum):
    CHESSBOARD = ColorDistanceChessboard
    TAXICAB    = ColorDistanceTaxicab
    EUCLIDEAN  = ColorDistanceEuclidean
    HSV        = ColorDistanceHsv


class ColorPalette:
    def __init__(self, colors: list[Color]):
        self._colors = colors

    def __len__(self) -> int:
        return len(self._colors)

    def __getitem__(self, index: int) -> Color:
        return self._colors[index]

    def find_nearest_indexes(self, color: Color, distance: ColorDistance, n: int = 1) -> list[tuple[int, float]]:
        """Indexes of the n colors nearest to color, nearest first, with their distances."""
        n = min(max(n, 1), len(self._colors))

        pairs = [
            (index, distance.value.calc(c, color))
                for index, c in enumerate(self._colors)
        ]
        pairs.sort(key=lambda p: p[1])
        return pairs[:n]
