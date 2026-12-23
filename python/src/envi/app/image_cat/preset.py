from envi.app.image_cat.ditherer import Ditherer
from envi.app.image_cat.renderer import Renderer
from envi.type.color_palette import ColorDistance

from dataclasses import dataclass


@dataclass(frozen=True)
class PresetCell:
    renderer: Renderer
    distance: ColorDistance
    ditherer: Ditherer


@dataclass(frozen=True)
class Preset:
    """
    A table of renderings of one image, to compare settings side by side.
    """

    name: str
    rows: tuple[tuple[PresetCell, ...], ...]

    @property
    def row_count(self) -> int:
        return len(self.rows)

    @property
    def column_count(self) -> int:
        return max(len(row) for row in self.rows)


_DITHERERS = (Ditherer.CHECK_1X1, Ditherer.CHECK_2X2, Ditherer.CHECK_4X4)


PRESETS = (
    Preset(
        name = "nocolor",
        rows = (
            tuple(PresetCell(renderer=Renderer.BLACK_WHITE, distance=ColorDistance.TAXICAB, ditherer=d) for d in _DITHERERS),
        ),
    ),
    Preset(
        name = "ansi",
        rows = (
            tuple(PresetCell(renderer=Renderer.ANSI, distance=ColorDistance.TAXICAB, ditherer=d) for d in _DITHERERS),
        ),
    ),
    Preset(
        name = "ansi-all",
        rows = tuple(
            tuple(
                PresetCell(renderer=Renderer.ANSI, distance=distance, ditherer=ditherer)
                    for distance in (ColorDistance.CHESSBOARD, ColorDistance.TAXICAB, ColorDistance.EUCLIDEAN)
            )
                for ditherer in _DITHERERS
        ),
    ),
    Preset(
        name = "256",
        rows = (
            tuple(PresetCell(renderer=Renderer.INDEXED, distance=ColorDistance.TAXICAB, ditherer=d) for d in _DITHERERS),
        ),
    ),
    Preset(
        name = "all",
        rows = tuple(
            tuple(
                PresetCell(renderer=renderer, distance=ColorDistance.TAXICAB, ditherer=ditherer)
                    for ditherer in (*_DITHERERS, Ditherer.RANDOM)
            )
                for renderer in (Renderer.BLACK_WHITE, Renderer.ANSI, Renderer.INDEXED)
        ),
    ),
)
