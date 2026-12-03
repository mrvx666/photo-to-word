from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ExportResult:
    output_path: Path
    exported_count: int
    skipped: list[str]
