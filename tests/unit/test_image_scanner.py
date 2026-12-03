from photo_to_word.services.image_scanner import scan_images


def test_scan_images_filters_files_and_naturally_sorts(tmp_path) -> None:
    for name in ("ZK10.JPG", "ZK2.png", "notes.txt", "ZK1.jpeg"):
        (tmp_path / name).write_bytes(b"data")
    (tmp_path / "child.jpg").mkdir()

    assert [path.name for path in scan_images(tmp_path)] == ["ZK1.jpeg", "ZK2.png", "ZK10.JPG"]
