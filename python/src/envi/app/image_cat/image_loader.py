from envi.app.image_cat.image.base import Image, ImageError

import functools
import importlib
import importlib.util
import sys
from dataclasses import dataclass
from enum import Enum


class ImageDriver(Enum):
    """
    The library that loads images. The first one installed is the default.
    """

    PILLOW = "pillow"
    OPENCV = "opencv"


@dataclass(frozen=True)
class _DriverInfo:
    module_name:     str  # The image class's module, imported only when the driver is used
    class_name:      str
    required_module: str
    pip_package:     str


_DRIVERS = {
    ImageDriver.PILLOW: _DriverInfo(
        module_name     = "envi.app.image_cat.image.pillow",
        class_name      = "ImagePillow",
        required_module = "PIL",
        pip_package     = "pillow",
    ),
    ImageDriver.OPENCV: _DriverInfo(
        module_name     = "envi.app.image_cat.image.opencv",
        class_name      = "ImageOpenCV",
        required_module = "cv2",
        pip_package     = "opencv-python",
    ),
}


def _install_hint(driver: ImageDriver) -> str:
    return f"$ {sys.executable} -m pip install {_DRIVERS[driver].pip_package}"


def is_driver_available(driver: ImageDriver) -> bool:
    return importlib.util.find_spec(_DRIVERS[driver].required_module) is not None


def default_driver() -> ImageDriver:
    """
    The first driver installed. Raise ImageError, saying what to install, if none is.
    """
    for driver in ImageDriver:
        if is_driver_available(driver):
            return driver

    hints = "\n".join(_install_hint(driver) for driver in ImageDriver)
    raise ImageError(f"No image library is installed. Install one of them:\n{hints}")


@functools.cache
def load_image(file_path: str, driver: ImageDriver) -> Image:
    """
    Raise ImageError or OSError if the driver isn't installed or the file isn't an image.
    """
    if not is_driver_available(driver):
        raise ImageError(f"Image driver '{driver.value}' is not installed. Install it:\n{_install_hint(driver)}")

    info = _DRIVERS[driver]
    image_class: type[Image] = getattr(importlib.import_module(info.module_name), info.class_name)
    return image_class.load_from_file(file_path=file_path)


@functools.cache
def load_image_and_resize(file_path: str, driver: ImageDriver, max_width: int | None, max_height: int | None) -> Image:
    return load_image(file_path=file_path, driver=driver).thumbnail(max_width=max_width, max_height=max_height)
