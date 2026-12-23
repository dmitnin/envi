from envi.type.color import Color

from abc import ABC, abstractmethod
from typing import Self


class ImageError(Exception):
    """
    An image that can't be loaded.
    """


class Image(ABC):
    """
    A loaded image, whichever library loaded it.
    """

    @classmethod
    @abstractmethod
    def load_from_file(cls, file_path: str) -> Self:
        """
        Raise OSError or ImageError if the file can't be read as an image.
        """

    @property
    @abstractmethod
    def width(self) -> int:
        ...

    @property
    @abstractmethod
    def height(self) -> int:
        ...

    @abstractmethod
    def get_pixel(self, x: int, y: int) -> Color:
        ...

    @abstractmethod
    def resize(self, width: int, height: int) -> Self:
        ...

    def thumbnail(self, max_width: int | None, max_height: int | None) -> Self:
        """
        Shrink to fit, keeping the aspect ratio. Never enlarges.
        """
        width, height = self.fit_size(self.width, self.height, max_width, max_height)
        if (width, height) == (self.width, self.height):
            return self

        return self.resize(width, height)

    @classmethod
    def fit_size(cls, width: int, height: int, max_width: int | None, max_height: int | None) -> tuple[int, int]:
        """
        The largest size up to (width, height) within the limits, with the same aspect ratio, at least 1×1.
        """
        fit_width = min(width, max_width if max_width is not None else width)
        fit_height = min(height, max_height if max_height is not None else height)

        if (fit_width, fit_height) == (width, height):
            return (width, height)

        if fit_width * height <= width * fit_height:
            fit_height = int(height * fit_width / width)
        else:
            fit_width = int(width * fit_height / height)

        return (max(fit_width, 1), max(fit_height, 1))
