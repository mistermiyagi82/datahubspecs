import pandas as pd
import pytest

from app.checks.phase4_content.c0413_duplicate_rows_keys import DuplicateRowsKeysCheck
from app.models.check_config import CheckConfig
from app.models.enums import Severity
from tests.test_checks.test_phase4.conftest import make_ctx


@pytest.fixture
def check():
    return DuplicateRowsKeysCheck()


class TestDuplicateRowsKeys:
    def test_no_duplicates_returns_info(self, check, config, tmp_path):
        df = pd.DataFrame({"id": [1, 2, 3], "name": ["Alice", "Bob", "Charlie"]})
        ctx = make_ctx(df, tmp_path)

        findings = check.execute(ctx, config)

        assert any(f.severity == Severity.INFO for f in findings)
        assert not any(f.severity == Severity.WARNING for f in findings)
        assert not any(f.severity == Severity.ERROR for f in findings)

    def test_full_row_duplicates_give_warning(self, check, config, tmp_path):
        df = pd.DataFrame({"id": [1, 1, 2], "name": ["Alice", "Alice", "Bob"]})
        ctx = make_ctx(df, tmp_path)

        findings = check.execute(ctx, config)

        warnings = [f for f in findings if f.severity == Severity.WARNING]
        assert len(warnings) == 1
        assert warnings[0].details["duplicate_row_count"] == 2

    def test_key_column_duplicates_give_error(self, check, tmp_path):
        df = pd.DataFrame({"id": [1, 1, 2], "name": ["Alice", "Bob", "Charlie"]})
        ctx = make_ctx(df, tmp_path)
        cfg = CheckConfig(key_columns=["id"])

        findings = check.execute(ctx, cfg)

        errors = [f for f in findings if f.severity == Severity.ERROR]
        assert len(errors) == 1
        assert errors[0].details["duplicate_key_count"] == 2
        assert errors[0].details["key_columns"] == ["id"]

    def test_unique_key_columns_gives_info(self, check, tmp_path):
        df = pd.DataFrame({"id": [1, 2, 3], "name": ["Alice", "Alice", "Bob"]})
        ctx = make_ctx(df, tmp_path)
        cfg = CheckConfig(key_columns=["id"])

        findings = check.execute(ctx, cfg)

        # No error for key columns
        errors = [f for f in findings if f.severity == Severity.ERROR]
        assert len(errors) == 0

    def test_example_rows_in_details(self, check, config, tmp_path):
        df = pd.DataFrame({"a": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]})
        ctx = make_ctx(df, tmp_path)

        findings = check.execute(ctx, config)

        warn = [f for f in findings if f.severity == Severity.WARNING][0]
        assert "example_rows" in warn.details
        assert len(warn.details["example_rows"]) <= 10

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
