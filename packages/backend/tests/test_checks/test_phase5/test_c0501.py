from pathlib import Path
import pandas as pd
import pytest
from app.checks.phase5_consistency.c0501_date_order import DateOrderCheck
from app.models.file_context import FileContext
from app.models.check_config import CheckConfig
from app.models.enums import Severity


def make_ctx(df):
    ctx = FileContext(file_path=Path("x.csv"), original_filename="x.csv", file_size_bytes=100)
    ctx.dataframe = df
    return ctx

def test_date_order_unconfigured():
    ctx = make_ctx(pd.DataFrame({"a": ["2024-01-01"]}))
    findings = DateOrderCheck().execute(ctx, CheckConfig())
    assert len(findings) == 1 and findings[0].severity == Severity.INFO

def test_date_order_clean():
    df = pd.DataFrame({"start": ["2024-01-01", "2024-02-01"], "end": ["2024-01-31", "2024-02-28"]})
    ctx = make_ctx(df)
    config = CheckConfig(start_date_column="start", end_date_column="end")
    assert DateOrderCheck().execute(ctx, config) == []

def test_date_order_violation():
    df = pd.DataFrame({"start": ["2024-03-01", "2024-01-01"], "end": ["2024-02-01", "2024-01-31"]})
    ctx = make_ctx(df)
    config = CheckConfig(start_date_column="start", end_date_column="end")
    findings = DateOrderCheck().execute(ctx, config)
    assert len(findings) == 1 and findings[0].severity == Severity.ERROR
    assert findings[0].details["violation_count"] == 1
