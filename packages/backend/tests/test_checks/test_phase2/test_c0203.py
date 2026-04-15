import pandas as pd
import pytest

from app.checks.phase2_structure.c0203_empty_rows_columns import EmptyRowsColumnsCheck
from app.models.check_config import CheckConfig
from app.models.enums import Severity
from tests.test_checks.test_phase2.conftest import make_csv_context


@pytest.fixture
def check():
    return EmptyRowsColumnsCheck()


@pytest.fixture
def config():
    return CheckConfig()


class TestEmptyRowsColumns:
    def test_clean_data(self, check, config, tmp_path):
        df = pd.DataFrame({
            "Name": ["Alice", "Bob"],
            "Age": ["30", "25"],
        })
        ctx = make_csv_context(df, tmp_path)

        findings = check.execute(ctx, config)

        assert len(findings) == 1
        assert findings[0].severity == Severity.INFO

    def test_empty_rows(self, check, config, tmp_path):
        df = pd.DataFrame({
            "Name": ["Alice", "", "Bob"],
            "Age": ["30", "", "25"],
        })
        ctx = make_csv_context(df, tmp_path)

        findings = check.execute(ctx, config)

        assert len(findings) == 1
        assert findings[0].severity == Severity.WARNING
        assert 2 in findings[0].details["empty_rows"]  # row 2 (1-indexed)

    def test_empty_columns(self, check, config, tmp_path):
        df = pd.DataFrame({
            "Name": ["Alice", "Bob"],
            "Empty": ["", ""],
            "Age": ["30", "25"],
        })
        ctx = make_csv_context(df, tmp_path)

        findings = check.execute(ctx, config)

        assert len(findings) == 1
        assert findings[0].severity == Severity.WARNING
        assert "Empty" in findings[0].details["empty_columns"]

    def test_both_empty_rows_and_columns(self, check, config, tmp_path):
        df = pd.DataFrame({
            "Name": ["Alice", "", "Bob"],
            "Empty": ["", "", ""],
            "Age": ["30", "", "25"],
        })
        ctx = make_csv_context(df, tmp_path)

        findings = check.execute(ctx, config)

        assert len(findings) == 1
        assert findings[0].severity == Severity.WARNING
        assert "empty_rows" in findings[0].details
        assert "empty_columns" in findings[0].details

    def test_no_dataframe(self, check, config):
        from app.models.file_context import FileContext
        from pathlib import Path

        ctx = FileContext(
            file_path=Path("/nonexistent"),
            original_filename="test.csv",
            file_size_bytes=0,
        )
        findings = check.execute(ctx, config)
        assert findings == []
