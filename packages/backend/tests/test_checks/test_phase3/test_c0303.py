import pandas as pd
import pytest

from app.checks.phase3_statistics.c0303_uniqueness import UniquenessCheck
from app.models.check_config import CheckConfig
from app.models.enums import Severity
from tests.test_checks.test_phase3.conftest import make_ctx


@pytest.fixture
def check():
    return UniquenessCheck()


class TestUniqueness:
    def test_fully_unique_column(self, check, config, tmp_path):
        df = pd.DataFrame({"id": [1, 2, 3, 4, 5]})
        ctx = make_ctx(df, tmp_path)

        check.execute(ctx, config)

        assert ctx.metadata["uniqueness"]["id"] == pytest.approx(1.0)

    def test_fully_duplicate_column(self, check, config, tmp_path):
        df = pd.DataFrame({"status": ["active", "active", "active", "active", "active"]})
        ctx = make_ctx(df, tmp_path)

        check.execute(ctx, config)

        assert ctx.metadata["uniqueness"]["status"] == pytest.approx(0.2)

    def test_partial_uniqueness(self, check, config, tmp_path):
        df = pd.DataFrame({"code": ["A", "B", "A", "C", "B"]})
        ctx = make_ctx(df, tmp_path)

        check.execute(ctx, config)

        # 3 unique out of 5 rows = 0.6
        assert ctx.metadata["uniqueness"]["code"] == pytest.approx(0.6)

    def test_returns_info_findings_only(self, check, config, tmp_path):
        df = pd.DataFrame({"a": [1, 2, 3], "b": [1, 1, 1]})
        ctx = make_ctx(df, tmp_path)

        findings = check.execute(ctx, config)

        assert all(f.severity == Severity.INFO for f in findings)
        assert len(findings) == 2  # one per column

    def test_metadata_stored_for_all_columns(self, check, config, tmp_path):
        df = pd.DataFrame({"x": [1, 2, 3], "y": ["a", "a", "b"]})
        ctx = make_ctx(df, tmp_path)

        check.execute(ctx, config)

        assert "x" in ctx.metadata["uniqueness"]
        assert "y" in ctx.metadata["uniqueness"]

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
