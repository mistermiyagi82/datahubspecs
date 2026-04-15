import pandas as pd
import pytest

from app.checks.phase4_content.c0402_required_columns_filled import RequiredColumnsFilledCheck
from app.models.check_config import CheckConfig
from app.models.enums import Severity
from tests.test_checks.test_phase4.conftest import make_ctx


@pytest.fixture
def check():
    return RequiredColumnsFilledCheck()


class TestRequiredColumnsFilled:
    def test_no_required_columns_configured_gives_info(self, check, tmp_path):
        df = pd.DataFrame({"a": [1, 2, 3]})
        ctx = make_ctx(df, tmp_path)
        cfg = CheckConfig()

        findings = check.execute(ctx, cfg)

        assert len(findings) == 1
        assert findings[0].severity == Severity.INFO

    def test_fully_filled_required_column_gives_info(self, check, tmp_path):
        df = pd.DataFrame({"name": ["Alice", "Bob", "Charlie"]})
        ctx = make_ctx(df, tmp_path)
        cfg = CheckConfig(required_columns=["name"])

        findings = check.execute(ctx, cfg)

        assert any(f.severity == Severity.INFO for f in findings)
        assert not any(f.severity == Severity.ERROR for f in findings)

    def test_required_column_with_empty_gives_error(self, check, tmp_path):
        df = pd.DataFrame({"name": ["Alice", None, "Charlie"]})
        ctx = make_ctx(df, tmp_path)
        cfg = CheckConfig(required_columns=["name"])

        findings = check.execute(ctx, cfg)

        errors = [f for f in findings if f.severity == Severity.ERROR]
        assert len(errors) == 1
        assert errors[0].column == "name"
        assert errors[0].details["empty_count"] == 1

    def test_required_column_with_whitespace_only_gives_error(self, check, tmp_path):
        df = pd.DataFrame({"id": ["001", "  ", "003"]})
        ctx = make_ctx(df, tmp_path)
        cfg = CheckConfig(required_columns=["id"])

        findings = check.execute(ctx, cfg)

        errors = [f for f in findings if f.severity == Severity.ERROR]
        assert len(errors) == 1

    def test_missing_required_column_gives_error(self, check, tmp_path):
        df = pd.DataFrame({"other": [1, 2, 3]})
        ctx = make_ctx(df, tmp_path)
        cfg = CheckConfig(required_columns=["nonexistent"])

        findings = check.execute(ctx, cfg)

        errors = [f for f in findings if f.severity == Severity.ERROR]
        assert len(errors) == 1
        assert errors[0].column == "nonexistent"

    def test_multiple_required_columns(self, check, tmp_path):
        df = pd.DataFrame({"id": [1, None, 3], "name": ["Alice", "Bob", None]})
        ctx = make_ctx(df, tmp_path)
        cfg = CheckConfig(required_columns=["id", "name"])

        findings = check.execute(ctx, cfg)

        errors = [f for f in findings if f.severity == Severity.ERROR]
        assert len(errors) == 2

    def test_example_rows_in_details(self, check, tmp_path):
        df = pd.DataFrame({"a": [None, 1, None, 2, None]})
        ctx = make_ctx(df, tmp_path)
        cfg = CheckConfig(required_columns=["a"])

        findings = check.execute(ctx, cfg)

        error = [f for f in findings if f.severity == Severity.ERROR][0]
        assert "example_rows" in error.details
        assert len(error.details["example_rows"]) <= 5
