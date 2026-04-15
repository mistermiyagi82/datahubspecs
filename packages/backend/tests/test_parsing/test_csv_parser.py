from pathlib import Path

import pandas as pd
import pytest

from app.models.enums import FileFormat
from app.models.file_context import FileContext
from app.parsing.csv_parser import parse_csv


def _make_ctx(file_path: Path, encoding: str = "utf-8") -> FileContext:
    return FileContext(
        file_path=file_path,
        original_filename=file_path.name,
        file_size_bytes=file_path.stat().st_size,
        format=FileFormat.CSV,
        encoding=encoding,
    )


class TestCsvParser:
    def test_semicolon_csv(self, fixtures_dir: Path):
        ctx = _make_ctx(fixtures_dir / "valid.csv")
        parse_csv(ctx)
        assert ctx.delimiter == ";"
        assert ctx.dataframe is not None
        assert len(ctx.dataframe) == 5
        assert list(ctx.dataframe.columns) == ["naam", "bedrag", "datum"]

    def test_comma_csv(self, fixtures_dir: Path):
        ctx = _make_ctx(fixtures_dir / "valid_comma.csv")
        parse_csv(ctx)
        assert ctx.delimiter == ","
        assert ctx.dataframe is not None
        assert len(ctx.dataframe) == 5

    def test_empty_csv(self, fixtures_dir: Path):
        ctx = _make_ctx(fixtures_dir / "empty.csv")
        parse_csv(ctx)
        assert ctx.dataframe is not None
        assert len(ctx.dataframe) == 0
        assert "naam" in ctx.dataframe.columns

    def test_all_values_are_strings(self, fixtures_dir: Path):
        ctx = _make_ctx(fixtures_dir / "valid.csv")
        parse_csv(ctx)
        for col in ctx.dataframe.columns:
            assert pd.api.types.is_string_dtype(ctx.dataframe[col])

    def test_keep_default_na_false(self, tmp_path: Path):
        """Empty strings should remain empty, not become NaN."""
        f = tmp_path / "na_test.csv"
        f.write_text("a;b\n;NA\nNone;\n")
        ctx = _make_ctx(f)
        parse_csv(ctx)
        assert ctx.dataframe.iloc[0]["a"] == ""
        assert ctx.dataframe.iloc[0]["b"] == "NA"
        assert ctx.dataframe.iloc[1]["a"] == "None"
        assert ctx.dataframe.iloc[1]["b"] == ""

    def test_latin1_encoding(self, fixtures_dir: Path):
        ctx = _make_ctx(fixtures_dir / "latin1.csv", encoding="latin-1")
        parse_csv(ctx)
        assert ctx.dataframe is not None
        assert len(ctx.dataframe) == 5
        assert "René" in ctx.dataframe.iloc[0]["naam"]
