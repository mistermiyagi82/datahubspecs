import pandas as pd
import pytest
from pathlib import Path

from app.models.file_context import FileContext
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat


@pytest.fixture
def config() -> CheckConfig:
    return CheckConfig()


def make_ctx(df: pd.DataFrame, tmp_path: Path, column_types: dict | None = None) -> FileContext:
    """Create a minimal FileContext for testing."""
    file_path = tmp_path / "test.csv"
    df.to_csv(file_path, index=False)
    ctx = FileContext(
        file_path=file_path,
        original_filename="test.csv",
        file_size_bytes=file_path.stat().st_size,
        format=FileFormat.CSV,
        encoding="utf-8",
        dataframe=df,
    )
    if column_types is not None:
        ctx.column_types = column_types
    return ctx
