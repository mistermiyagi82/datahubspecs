import pytest
import pandas as pd
from pathlib import Path

from app.models.file_context import FileContext
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat


@pytest.fixture
def default_config() -> CheckConfig:
    return CheckConfig()


def make_csv_context(
    df: pd.DataFrame,
    tmp_path: Path,
    filename: str = "test.csv",
    delimiter: str = ",",
    encoding: str = "utf-8",
    write_file: bool = True,
) -> FileContext:
    """Helper to create a FileContext for CSV testing."""
    file_path = tmp_path / filename
    if write_file:
        df.to_csv(file_path, index=False, sep=delimiter)
    ctx = FileContext(
        file_path=file_path,
        original_filename=filename,
        file_size_bytes=file_path.stat().st_size if file_path.exists() else 0,
        format=FileFormat.CSV,
        encoding=encoding,
        delimiter=delimiter,
        dataframe=df,
    )
    return ctx


def make_excel_context(
    df: pd.DataFrame,
    tmp_path: Path,
    filename: str = "test.xlsx",
    sheets: dict[str, pd.DataFrame] | None = None,
) -> FileContext:
    """Helper to create a FileContext for Excel testing."""
    file_path = tmp_path / filename
    df.to_excel(file_path, index=False)
    ctx = FileContext(
        file_path=file_path,
        original_filename=filename,
        file_size_bytes=file_path.stat().st_size,
        format=FileFormat.EXCEL,
        dataframe=df,
        sheets=sheets or {"Sheet1": df},
    )
    return ctx


def make_json_context(
    raw_json: dict | list,
    tmp_path: Path,
    df: pd.DataFrame | None = None,
    filename: str = "test.json",
) -> FileContext:
    """Helper to create a FileContext for JSON testing."""
    import json
    file_path = tmp_path / filename
    file_path.write_text(json.dumps(raw_json), encoding="utf-8")
    ctx = FileContext(
        file_path=file_path,
        original_filename=filename,
        file_size_bytes=file_path.stat().st_size,
        format=FileFormat.JSON,
        encoding="utf-8",
        dataframe=df,
        raw_json=raw_json,
    )
    return ctx
