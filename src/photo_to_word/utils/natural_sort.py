"""自然排序支持。"""

import re


def natural_sort_key(value: str) -> tuple[object, ...]:
    """Return a case-insensitive key that compares embedded digits numerically."""
    return tuple(
        int(part) if part.isdigit() else part.casefold()
        for part in re.split(r"(\d+)", value)
    )
