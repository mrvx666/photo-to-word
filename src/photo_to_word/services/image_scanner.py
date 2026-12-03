"""扫描可导出的图片文件。"""

from pathlib import Path

from photo_to_word.utils.natural_sort import natural_sort_key

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def scan_images(folder: Path) -> list[Path]:
    """Return supported regular files directly inside *folder* in natural order."""
    return sorted(
        (path for path in folder.iterdir() if path.is_file() and path.suffix.casefold() in SUPPORTED_EXTENSIONS),
        key=lambda path: natural_sort_key(path.name),
    )
