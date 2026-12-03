from pathlib import Path

from docx import Document
from PIL import Image

from photo_to_word.models.export_options import ExportOptions, LayoutMode, PaperOrientation
from photo_to_word.services.word_exporter import NoExportableImagesError, export_word


def make_image(path: Path) -> Path:
    Image.new("RGB", (1200, 800), "navy").save(path)
    return path


def test_export_creates_a4_docx_with_filenames_and_progress(tmp_path) -> None:
    images = [make_image(tmp_path / f"ZK{number}.jpg") for number in range(1, 6)]
    updates: list[tuple[int, int, str]] = []
    result = export_word(
        ExportOptions(images, tmp_path / "out.docx", LayoutMode.A4),
        lambda done, total, name: updates.append((done, total, name)),
    )

    document = Document(result.output_path)
    text = "\n".join(cell.text for table in document.tables for row in table.rows for cell in row.cells)
    assert result.exported_count == 5
    assert result.skipped == []
    assert result.output_path.exists()
    assert "ZK1" in text
    assert updates[-1][:2] == (5, 5)


def test_export_rejects_when_every_image_is_invalid(tmp_path) -> None:
    bad = tmp_path / "bad.jpg"
    bad.write_bytes(b"not-an-image")

    try:
        export_word(ExportOptions([bad], tmp_path / "out.docx", LayoutMode.A4), lambda *_: None)
    except NoExportableImagesError:
        pass
    else:
        raise AssertionError("all invalid images must fail")
    assert not (tmp_path / "out.docx").exists()


def test_export_uses_requested_paper_orientation(tmp_path) -> None:
    image = make_image(tmp_path / "ZK1.jpg")
    result = export_word(ExportOptions([image], tmp_path / "out.docx", LayoutMode.A4, PaperOrientation.PORTRAIT), lambda *_: None)

    section = Document(result.output_path).sections[0]
    assert section.page_height > section.page_width


def test_export_uses_songti_for_chinese_and_times_for_latin(tmp_path) -> None:
    image = make_image(tmp_path / "工程 ZK12.jpg")
    result = export_word(ExportOptions([image], tmp_path / "out.docx", LayoutMode.A4), lambda *_: None)
    name_runs = Document(result.output_path).tables[0].cell(1, 0).paragraphs[0].runs

    assert any(run.text == "工程" and run.font.name == "宋体" for run in name_runs)
    assert any(run.text == " ZK12" and run.font.name == "Times New Roman" for run in name_runs)
