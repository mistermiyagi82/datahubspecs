import pandas as pd
import pytest

from app.checks.phase2_structure.c0204_file_dimensions import FileDimensionsCheck
from app.models.check_config import CheckConfig
from app.models.enums import Severity
from tests.test_checks.test_phase2.conftest import make_csv_context


@pytest.fixture
def check():
    return FileDimensionsCheck()


@pytest.fixture
def config():
    return CheckConfig()


class TestFileDimensions:
    def test_dimensions_set(self, check, config, tmp_path):
        df = pd.DataFrame({
            "A": ["1", "2", "3"],
            "B": ["x", "y", "z"],
            "C": ["a", "b", "c"],
        })
        ctx = make_csv_context(df, tmp_path)

        findings = check.execute(ctx, config)

        assert len(findings) == 1
        assert findings[0].severity == Severity.INFO
        assert ctx.row_count == 3
        assert ctx.column_count == 3
        assert findings[0].details["row_count"] == 3
        assert findings[0].details["column_count"] == 3

    def test_empty_dataframe(self, check, config, tmp_path):
        df = pd.DataFrame({"A": [], "B": []})
        ctx = make_csv_context(df, tmp_path)

        findings = check.execute(ctx, config)

        assert len(findings) == 1
        assert ctx.row_count == 0
        assert ctx.column_count == 2

    def test_single_row(self, check, config, tmp_path):
        df = pd.DataFrame({"Col1": ["val"]})
        ctx = make_csv_context(df, tmp_path)

        findings = check.execute(ctx, config)

        assert ctx.row_count == 1
        assert ctx.column_count == 1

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
