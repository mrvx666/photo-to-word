from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class LayoutMode(Enum):
    A4 = "A4"
    A3 = "A3"

    @property
    def columns(self) -> int:
        return 2 if self is LayoutMode.A4 else 3

    @property
    def capacity(self) -> int:
        return 4 if self is LayoutMode.A4 else 9


class PaperOrientation(Enum):
    LANDSCAPE = "landscape"
    PORTRAIT = "portrait"


@dataclass(frozen=True)
class ExportOptions:
    images: list[Path]
    output_path: Path
    layout: LayoutMode
    orientation: PaperOrientation = PaperOrientation.LANDSCAPE
