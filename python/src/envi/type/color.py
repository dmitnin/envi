import re
from dataclasses import dataclass


_PATTERN_HTML_COLOR = re.compile(r"^#([A-Fa-f0-9]{2})([A-Fa-f0-9]{2})([A-Fa-f0-9]{2})([A-Fa-f0-9]{2})?$")


@dataclass(frozen=True)
class Color:
    """An RGBA color, each channel from 0.0 to 1.0."""

    red:   float
    green: float
    blue:  float
    alpha: float

    @classmethod
    def of(cls, value: str) -> "Color":
        """Parse an HTML-like color, '#RRGGBB' or '#RRGGBBAA'."""
        def hex_to_float(s: str) -> float:
            return int(s, 16) / 255

        if match := _PATTERN_HTML_COLOR.match(value):
            return cls(
                red   = hex_to_float(match.group(1)),
                green = hex_to_float(match.group(2)),
                blue  = hex_to_float(match.group(3)),
                alpha = hex_to_float(match.group(4) or "FF"),
            )
        raise ValueError(f"Invalid color format {value!r}")

    def to_rgb(self) -> tuple[float, float, float]:
        return (self.red, self.green, self.blue)

    def to_rgba(self) -> tuple[float, float, float, float]:
        return (self.red, self.green, self.blue, self.alpha)

    def blend(self, bg_color: "Color") -> "Color":
        """This color drawn over bg_color, with this color's alpha as its opacity."""
        if self.alpha == 0.0:
            return bg_color
        if self.alpha == 1.0:
            return self

        t = self.alpha

        def _blend(fg: float, bg: float) -> float:
            return fg * t + bg * (1 - t)

        return Color(
            red   = _blend(self.red,   bg_color.red),
            green = _blend(self.green, bg_color.green),
            blue  = _blend(self.blue,  bg_color.blue),
            alpha = _blend(1.0,        bg_color.alpha),
        )

    def is_grayscale(self) -> bool:
        return self.red == self.green == self.blue

    def luminance(self) -> float:
        """Perceived brightness from 0.0 to 1.0 (ITU-R BT.601 weights)."""
        return (
            0.2990 * self.red +
            0.5870 * self.green +
            0.1140 * self.blue
        )

    def grayscale(self) -> "Color":
        if self.is_grayscale():
            return self

        lum = self.luminance()
        return Color(red=lum, green=lum, blue=lum, alpha=self.alpha)

    def scaled_red(self, size: int) -> int:
        return self._scale(self.red, size)

    def scaled_green(self, size: int) -> int:
        return self._scale(self.green, size)

    def scaled_blue(self, size: int) -> int:
        return self._scale(self.blue, size)

    def scaled_rgb(self, size: int) -> tuple[int, int, int]:
        return (
            self.scaled_red(size),
            self.scaled_green(size),
            self.scaled_blue(size),
        )

    def scaled_luminance(self, size: int) -> int:
        return self._scale(self.luminance(), size)

    @classmethod
    def _scale(cls, value: float, size: int) -> int:
        """Map 0.0..1.0 to one of size levels, 0..size-1."""
        return round(value * (size - 1))
