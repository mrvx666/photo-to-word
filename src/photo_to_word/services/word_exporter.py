"""创建包含照片表格的 DOCX。"""

from collections.abc import Callable
from pathlib import Path
from tempfile import TemporaryDirectory
import re

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm
from PIL import Image, ImageOps

from photo_to_word.models.export_options import ExportOptions, LayoutMode, PaperOrientation
from photo_to_word.models.export_result import ExportResult
from photo_to_word.services.output_guard import replace_output, temporary_output_path, validate_output_path


class NoExportableImagesError(RuntimeError):
    """Raised when no selected image can be read and exported."""


ProgressCallback = Callable[[int, int, str], None]


def _add_filename_runs(paragraph, filename: str) -> None:
    """Add Chinese and non-Chinese filename parts using their requested fonts."""
    for text in re.findall(r"[\u4e00-\u9fff]+|[^\u4e00-\u9fff]+", filename):
        run = paragraph.add_run(text)
        run.font.name = "宋体" if "\u4e00" <= text[0] <= "\u9fff" else "Times New Roman"


def _configure_document(document: Document, options: ExportOptions) -> None:
    section = document.sections[0]
    paper_width, paper_height = (Cm(21), Cm(29.7)) if options.layout is LayoutMode.A4 else (Cm(29.7), Cm(42))
    if options.orientation is PaperOrientation.LANDSCAPE:
        section.orientation = WD_ORIENT.LANDSCAPE
        section.page_width, section.page_height = paper_height, paper_width
    else:
        section.page_width, section.page_height = paper_width, paper_height
    section.top_margin = section.bottom_margin = Cm(1.5)
    section.left_margin = section.right_margin = Cm(1.5)


def _image_size(path: Path, max_width: Cm, max_height: Cm) -> tuple[Cm, Cm]:
    with Image.open(path) as image:
        width, height = ImageOps.exif_transpose(image).size
    ratio = min(float(max_width) / width, float(max_height) / height)
    return Cm(width * ratio / 360000), Cm(height * ratio / 360000)


def _add_page(document: Document, images: list[tuple[Path, Path]], options: ExportOptions) -> None:
    layout = options.layout
    table = document.add_table(rows=layout.columns * 2, cols=layout.columns)
    table.style = "Table Grid"
    page_width = 29.7 if options.orientation is PaperOrientation.LANDSCAPE else 21
    page_height = 21 if options.orientation is PaperOrientation.LANDSCAPE else 29.7
    if layout is LayoutMode.A3:
        page_width, page_height = page_width * 1.414, page_height * 1.414
    max_width = Cm((page_width - 3) / layout.columns - 0.3)
    max_height = Cm((page_height - 3) / (layout.columns) - 0.8)
    for index, (source, prepared) in enumerate(images):
        row = (index // layout.columns) * 2
        column = index % layout.columns
        picture_paragraph = table.cell(row, column).paragraphs[0]
        picture_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        width, height = _image_size(prepared, max_width, max_height)
        picture_paragraph.add_run().add_picture(str(prepared), width=width, height=height)
        name_paragraph = table.cell(row + 1, column).paragraphs[0]
        name_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _add_filename_runs(name_paragraph, source.stem)


def export_word(options: ExportOptions, on_progress: ProgressCallback) -> ExportResult:
    validate_output_path(options.output_path)
    document = Document()
    _configure_document(document, options)
    skipped: list[str] = []
    successful: list[tuple[Path, Path]] = []
    with TemporaryDirectory() as workspace:
        temp_dir = Path(workspace)
        for position, source in enumerate(options.images, start=1):
            try:
                prepared = temp_dir / f"{position}.png"
                with Image.open(source) as image:
                    ImageOps.exif_transpose(image).convert("RGB").save(prepared, "PNG")
                successful.append((source, prepared))
            except (OSError, ValueError):
                skipped.append(source.name)
            on_progress(position, len(options.images), source.name)
        if not successful:
            raise NoExportableImagesError("所有照片均无法读取，未生成 Word 文档。")
        for start in range(0, len(successful), options.layout.capacity):
            if start:
                document.add_page_break()
            _add_page(document, successful[start : start + options.layout.capacity], options)
        temporary = temporary_output_path(options.output_path)
        try:
            document.save(temporary)
            replace_output(temporary, options.output_path)
        finally:
            if temporary.exists():
                temporary.unlink()
    return ExportResult(options.output_path, len(successful), skipped)
