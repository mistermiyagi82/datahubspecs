from pathlib import Path

import pytest

from app.models.enums import FileFormat
from app.models.file_context import FileContext
from app.parsing.excel_parser import parse_excel


def _make_ctx(file_path: Path) -> FileContext:
    return FileContext(
        file_path=file_path,
        original_filename=file_path.name,
        file_size_bytes=file_path.stat().st_size,
        format=FileFormat.EXCEL,
    )


class TestExcelParser:
    def test_parse_dataframe(self, excel_file: Path):
        ctx = _make_ctx(excel_file)
        parse_excel(ctx)
        assert ctx.dataframe is not None
        assert len(ctx.dataframe) == 5

    def test_all_sheets_loaded(self, excel_file: Path):
        ctx = _make_ctx(excel_file)
        parse_excel(ctx)
        assert "Data" in ctx.sheets
        assert "Summary" in ctx.sheets
        assert len(ctx.sheets) == 2

    def test_formula_detection(self, excel_file: Path):
        ctx = _make_ctx(excel_file)
        parse_excel(ctx)
        formulas = ctx.metadata.get("formulas", {})
        assert "Data" in formulas
        assert "D2" in formulas["Data"]
        assert formulas["Data"]["D2"] == "=SUM(B2:B6)"

    def test_first_sheet_is_primary(self, excel_file: Path):
        ctx = _make_ctx(excel_file)
        parse_excel(ctx)
        # The primary dataframe should be from the first sheet ("Data")
        assert "naam" in ctx.dataframe.columns
