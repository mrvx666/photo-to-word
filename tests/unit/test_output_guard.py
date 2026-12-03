from photo_to_word.services.output_guard import normalize_output_path, validate_output_path


def test_normalize_output_path_adds_docx_suffix(tmp_path) -> None:
    assert normalize_output_path(str(tmp_path / "照片汇总")).name == "照片汇总.docx"


def test_validate_output_path_rejects_missing_parent(tmp_path) -> None:
    missing = tmp_path / "missing" / "out.docx"
    try:
        validate_output_path(missing)
    except ValueError as error:
        assert "不存在" in str(error)
    else:
        raise AssertionError("missing output folder should be rejected")
