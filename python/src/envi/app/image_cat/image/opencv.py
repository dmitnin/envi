# The OpenCV driver is optional: cv2 and numpy aren't in the venv, so pyright can't know their
# types. Basic mode checks this file without the errors for each value of an unknown type.
# pyright: basic

from envi.app.image_cat.image.base import Image, ImageError
from envi.type.color import Color

import cv2  # pyright: ignore[reportMissingImports]
import numpy  # pyright: ignore[reportMissingImports]
from typing import Self, override


class ImageOpenCV(Image):
    def __init__(self, image: numpy.ndarray):
        # Grayscale images have no channel axis; make every image BGRA.
        match image.shape:
            case (_, _):
                image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGRA)
            case (_, _, 3):
                image = cv2.cvtColor(image, cv2.COLOR_BGR2BGRA)
            case (_, _, 4):
                pass
            case _:
                raise ImageError(f"Unsupported image shape {image.shape}")

        self._image = image
        # 8-bit images go up to 255, 16-bit ones to 65535.
        self._max = float(numpy.iinfo(image.dtype).max) if numpy.issubdtype(image.dtype, numpy.integer) else 1.0

    @classmethod
    @override
    def load_from_file(cls, file_path: str) -> Self:
        image = cv2.imread(file_path, cv2.IMREAD_UNCHANGED)
        if image is None:
            raise ImageError(f"Cannot read image '{file_path}'")
        return cls(image=image)

    @property
    @override
    def width(self) -> int:
        return self._image.shape[1]

    @property
    @override
    def height(self) -> int:
        return self._image.shape[0]

    @override
    def get_pixel(self, x: int, y: int) -> Color:
        b, g, r, a = self._image[y, x]
        return Color(red=r / self._max, green=g / self._max, blue=b / self._max, alpha=a / self._max)

    @override
    def resize(self, width: int, height: int) -> Self:
        return type(self)(image=cv2.resize(self._image, (width, height), interpolation=cv2.INTER_AREA))
