from photo_to_word.ui.main_window import MainWindow


def test_generate_is_disabled_until_a_photo_folder_is_selected(qtbot, tmp_path) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    assert not window.generate_button.isEnabled()

    (tmp_path / "one.jpg").write_bytes(b"not-read-yet")
    window.set_photo_folder(tmp_path)

    assert window.generate_button.isEnabled()
    assert "1" in window.scan_status.text()
    assert window.output_edit.text().endswith("照片汇总.docx")
    assert window.landscape_radio.isChecked()
    assert window.auto_open_checkbox.isChecked()
    assert window.auto_open_checkbox.parentWidget() is window.action_bar
    assert window.layout_card.parentWidget() is window.settings_row
    assert window.orientation_card.parentWidget() is window.settings_row
