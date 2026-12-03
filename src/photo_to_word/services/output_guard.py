"""输出 Word 文件路径的校验与替换。"""

from pathlib import Path
from uuid import uuid4


def normalize_output_path(value: str) -> Path:
    path = Path(value.strip())
    return path if path.suffix.casefold() == ".docx" else path.with_suffix(".docx")


def validate_output_path(path: Path) -> None:
    if not str(path).strip() or path.name == ".docx":
        raise ValueError("请选择有效的 Word 输出文件路径。")
    if not path.parent.is_dir():
        raise ValueError("输出目录不存在，请重新选择保存位置。")


def temporary_output_path(target: Path) -> Path:
    return target.with_name(f".{target.stem}.{uuid4().hex}.tmp.docx")


def replace_output(temporary: Path, target: Path) -> None:
    temporary.replace(target)
