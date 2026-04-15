import pandas as pd
import pytest

from app.checks.phase3_statistics.c0301_fill_rate import FillRateCheck
from app.models.check_config import CheckConfig
from app.models.enums import Severity
from tests.test_checks.test_phase3.conftest import make_ctx


@pytest.fixture
def check():
    return FillRateCheck()


class TestFillRate:
    def test_all_filled_returns_info(self, check, config, tmp_path):
        df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
        ctx = make_ctx(df, tmp_path)

        findings = check.execute(ctx, config)

        assert all(f.severity == Severity.INFO for f in findings)
        assert len(findings) == 2  # one per column
        assert {f.column for f in findings} == {"a", "b"}
        assert all(f.details["fill_rate"] == 1.0 for f in findings)
        assert "fill_rates" in ctx.metadata
        assert ctx.metadata["fill_rates"]["a"] == 1.0
        assert ctx.metadata["fill_rates"]["b"] == 1.0

    def test_column_below_threshold_gives_warning(self, check, tmp_path):
        df = pd.DataFrame({"a": [1, None, None, None, None]})
        cfg = CheckConfig(fill_rate_threshold=0.5)
        ctx = make_ctx(df, tmp_path)

        findings = check.execute(ctx, cfg)

        assert any(f.severity == Severity.WARNING for f in findings)
        warn = [f for f in findings if f.severity == Severity.WARNING][0]
        assert warn.column == "a"
        assert warn.details["fill_rate"] == pytest.approx(0.2)
        assert warn.details["fill_rate"] == pytest.approx(0.2)

    def test_empty_string_cells_count_as_empty(self, check, config, tmp_path):
        df = pd.DataFrame({"a": ["hello", "  ", "", "world", None]})
        cfg = CheckConfig(fill_rate_threshold=0.9)
        ctx = make_ctx(df, tmp_path)

        findings = check.execute(ctx, cfg)

        # 2 out of 5 are filled → fill_rate = 0.4
        assert any(f.severity == Severity.WARNING for f in findings)
        fill_rate = ctx.metadata["fill_rates"]["a"]
        assert fill_rate == pytest.approx(0.4)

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

    def test_metadata_stored_for_all_columns(self, check, config, tmp_path):
        df = pd.DataFrame({"x": [1, 2], "y": [None, None]})
        ctx = make_ctx(df, tmp_path)

        check.execute(ctx, config)

        assert "x" in ctx.metadata["fill_rates"]
        assert "y" in ctx.metadata["fill_rates"]
        assert ctx.metadata["fill_rates"]["x"] == 1.0
        assert ctx.metadata["fill_rates"]["y"] == 0.0
