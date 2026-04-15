from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from app.models.enums import FileFormat


@dataclass
class FileContext:
    # Creation fields
    file_path: Path
    original_filename: str
    file_size_bytes: int

    # Phase 1 fields
    format: FileFormat = FileFormat.UNKNOWN
    encoding: str | None = None
    delimiter: str | None = None

    # Parsing fields
    dataframe: pd.DataFrame | None = None
    sheets: dict[str, pd.DataFrame] = field(default_factory=dict)
    raw_json: dict | list | None = None
    raw_xml_tree: object | None = None

    # Phase 2 fields
    column_names: list[str] = field(default_factory=list)
    row_count: int = 0
    column_count: int = 0

    # Phase 3 fields
    column_types: dict[str, str] = field(default_factory=dict)

    # Escape hatch
    metadata: dict = field(default_factory=dict)
