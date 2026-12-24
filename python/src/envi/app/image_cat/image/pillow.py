from envi.app.image_cat.image.base import Image
from envi.type.color import Color

from PIL import Image as PILImage
from typing import Self, cast, override


class ImagePillow(Image):
    def __init__(self, image: PILImage.Image):
        # convert() clips 16-bit grays to 0..255 instead of scaling them down.
        if image.mode.startswith("I;16"):
            # Pillow's types for point() mention numpy, which isn't installed: partly unknown
            image = image.convert("I").point(lambda value: value * (1 / 256)).convert("L")  # pyright: ignore[reportUnknownMemberType]
        self._image = image.convert("RGBA")
        pixels = self._image.load()
        if pixels is None:
            raise OSError("Image has no pixel data")
        self._pixels = pixels

    @classmethod
    @override
    def load_from_file(cls, file_path: str) -> Self:
        # Raises OSError, including PIL.UnidentifiedImageError for a file that isn't an image.
        with PILImage.open(file_path) as image:
            return cls(image=image)

    @property
    @override
    def width(self) -> int:
        return self._image.size[0]

    @property
    @override
    def height(self) -> int:
        return self._image.size[1]

    @override
    def get_pixel(self, x: int, y: int) -> Color:
        # An RGBA image's pixel is always 4 ints 0..255
        r, g, b, a = cast(tuple[int, int, int, int], self._pixels[x, y])
        return Color(red=r / 255, green=g / 255, blue=b / 255, alpha=a / 255)

    @override
    def resize(self, width: int, height: int) -> Self:
        return type(self)(
            # Pillow's types for resize() mention numpy, which isn't installed: partly unknown
            image = self._image.resize(size=(width, height), resample=PILImage.Resampling.LANCZOS),  # pyright: ignore[reportUnknownMemberType]
        )
