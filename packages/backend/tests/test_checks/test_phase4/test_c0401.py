import pandas as pd
import pytest

from app.checks.phase4_content.c0401_empty_cells import EmptyCellsCheck
from app.models.check_config import CheckConfig
from app.models.enums import Severity
from tests.test_checks.test_phase4.conftest import make_ctx


@pytest.fixture
def check():
    return EmptyCellsCheck()


class TestEmptyCells:
    def test_no_empty_cells_returns_info(self, check, config, tmp_path):
        df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
        ctx = make_ctx(df, tmp_path)

        findings = check.execute(ctx, config)

        assert len(findings) == 1
        assert findings[0].severity == Severity.INFO

    def test_nan_cell_detected(self, check, config, tmp_path):
        df = pd.DataFrame({"a": [1, None, 3]})
        ctx = make_ctx(df, tmp_path)

        findings = check.execute(ctx, config)

        assert any(f.severity == Severity.WARNING for f in findings)
        warn = [f for f in findings if f.severity == Severity.WARNING][0]
        assert warn.column == "a"
        assert warn.details["empty_count"] == 1

    def test_whitespace_string_detected(self, check, config, tmp_path):
        df = pd.DataFrame({"name": ["Alice", "  ", "Charlie"]})
        ctx = make_ctx(df, tmp_path)

        findings = check.execute(ctx, config)

        assert any(f.severity == Severity.WARNING for f in findings)
        warn = [f for f in findings if f.severity == Severity.WARNING][0]
        assert warn.details["empty_count"] == 1

    def test_empty_string_detected(self, check, config, tmp_path):
        df = pd.DataFrame({"code": ["A001", "", "A003"]})
        ctx = make_ctx(df, tmp_path)

        findings = check.execute(ctx, config)

        assert any(f.severity == Severity.WARNING for f in findings)

    def test_example_rows_populated(self, check, config, tmp_path):
        df = pd.DataFrame({"a": [None, 1, None, 2, None]})
        ctx = make_ctx(df, tmp_path)

        findings = check.execute(ctx, config)

        warn = [f for f in findings if f.severity == Severity.WARNING][0]
        assert "example_rows" in warn.details
        assert len(warn.details["example_rows"]) <= 5

    def test_multiple_columns_with_empties(self, check, config, tmp_path):
        df = pd.DataFrame({"a": [None, 1], "b": [1, None]})
        ctx = make_ctx(df, tmp_path)

        findings = check.execute(ctx, config)

        warnings = [f for f in findings if f.severity == Severity.WARNING]
        assert len(warnings) == 2

    def test_no_dataframe_returns_empty(self, check, config, tmp_path):
        from app.models.file_context import FileContext
        from app.models.enums import FileFormat
        from pathlib import Path

        ctx = FileContext(
            file_path=Path("/nonexistent"),
            original_filename="test.csv",
            file_size_bytes=0,
            format=FileFormat.CSV,
        )
        findings = check.execute(ctx, config)
        assert findings == []
