import pandas as pd
import pytest

from app.checks.phase3_statistics.c0302_datatype_detection import DatatypeDetectionCheck
from app.models.check_config import CheckConfig
from app.models.enums import Severity
from tests.test_checks.test_phase3.conftest import make_ctx


@pytest.fixture
def check():
    return DatatypeDetectionCheck()


class TestDatatypeDetection:
    def test_integer_column_detected(self, check, config, tmp_path):
        df = pd.DataFrame({"age": ["25", "30", "45", "22", "33"]})
        ctx = make_ctx(df, tmp_path)

        check.execute(ctx, config)

        assert ctx.column_types["age"] == "integer"

    def test_float_column_detected(self, check, config, tmp_path):
        df = pd.DataFrame({"price": ["1.5", "2.75", "3.0", "10.99", "0.5"]})
        ctx = make_ctx(df, tmp_path)

        check.execute(ctx, config)

        assert ctx.column_types["price"] in ("float", "integer")

    def test_date_column_detected(self, check, config, tmp_path):
        df = pd.DataFrame({"date": ["2024-01-01", "2024-02-15", "2024-03-30", "2024-04-01", "2024-05-20"]})
        ctx = make_ctx(df, tmp_path)

        check.execute(ctx, config)

        assert ctx.column_types["date"] == "date"

    def test_string_column_detected(self, check, config, tmp_path):
        df = pd.DataFrame({"name": ["Alice", "Bob", "Charlie", "Diana", "Eve"]})
        ctx = make_ctx(df, tmp_path)

        check.execute(ctx, config)

        assert ctx.column_types["name"] == "string"

    def test_boolean_column_detected(self, check, config, tmp_path):
        df = pd.DataFrame({"active": ["true", "false", "true", "true", "false"]})
        ctx = make_ctx(df, tmp_path)

        check.execute(ctx, config)

        assert ctx.column_types["active"] == "boolean"

    def test_returns_info_finding_per_column(self, check, config, tmp_path):
        df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
        ctx = make_ctx(df, tmp_path)

        findings = check.execute(ctx, config)

        assert len(findings) == 2
        assert all(f.severity == Severity.INFO for f in findings)

    def test_sets_column_types_on_ctx(self, check, config, tmp_path):
        df = pd.DataFrame({"num": ["1", "2", "3"], "txt": ["a", "b", "c"]})
        ctx = make_ctx(df, tmp_path)

        check.execute(ctx, config)

        assert "num" in ctx.column_types
        assert "txt" in ctx.column_types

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
