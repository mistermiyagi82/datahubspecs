import pandas as pd
import pytest

from app.checks.phase2_structure.c0201_column_headers import ColumnHeadersCheck
from app.models.check_config import CheckConfig
from app.models.enums import Severity
from tests.test_checks.test_phase2.conftest import make_csv_context


@pytest.fixture
def check():
    return ColumnHeadersCheck()


@pytest.fixture
def config():
    return CheckConfig()


class TestColumnHeaders:
    def test_good_headers(self, check, config, tmp_path):
        df = pd.DataFrame({"Name": ["Alice"], "Age": ["30"], "City": ["Amsterdam"]})
        ctx = make_csv_context(df, tmp_path)

        findings = check.execute(ctx, config)

        assert len(findings) == 1
        assert findings[0].severity == Severity.INFO
        assert ctx.column_names == ["Name", "Age", "City"]
        assert ctx.column_count == 3

    def test_auto_generated_headers(self, check, config, tmp_path):
        df = pd.DataFrame({"Unnamed: 0": ["a"], "Unnamed: 1": ["b"], "Column3": ["c"]})
        ctx = make_csv_context(df, tmp_path)

        findings = check.execute(ctx, config)

        severities = [f.severity for f in findings]
        assert Severity.WARNING in severities
        # Should still set column_names
        assert ctx.column_names == ["Unnamed: 0", "Unnamed: 1", "Column3"]

    def test_duplicate_headers(self, check, config, tmp_path):
        df = pd.DataFrame([[1, 2, 3]], columns=["Name", "Age", "Name"])
        ctx = make_csv_context(df, tmp_path)

        findings = check.execute(ctx, config)

        severities = [f.severity for f in findings]
        assert Severity.ERROR in severities
        error_finding = [f for f in findings if f.severity == Severity.ERROR][0]
        assert "Name" in str(error_finding.details)

    def test_empty_column_name(self, check, config, tmp_path):
        df = pd.DataFrame([[1, 2]], columns=["Name", ""])
        ctx = make_csv_context(df, tmp_path)

        findings = check.execute(ctx, config)

        severities = [f.severity for f in findings]
        assert Severity.ERROR in severities

    def test_no_dataframe(self, check, config, tmp_path):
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
