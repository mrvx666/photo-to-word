from photo_to_word.utils.natural_sort import natural_sort_key


def test_natural_sort_orders_embedded_numbers_numerically() -> None:
    names = ["ZK10.jpg", "ZK2.jpg", "ZK1.jpg"]

    assert sorted(names, key=natural_sort_key) == ["ZK1.jpg", "ZK2.jpg", "ZK10.jpg"]


def test_natural_sort_is_case_insensitive() -> None:
    names = ["b2.jpg", "A10.jpg", "a2.jpg"]

    assert sorted(names, key=natural_sort_key) == ["a2.jpg", "A10.jpg", "b2.jpg"]
