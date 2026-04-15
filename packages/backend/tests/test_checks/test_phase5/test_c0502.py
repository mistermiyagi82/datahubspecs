from pathlib import Path
import pandas as pd
import pytest
from app.checks.phase5_consistency.c0502_amounts_add_up import AmountsAddUpCheck
from app.models.file_context import FileContext
from app.models.check_config import CheckConfig
from app.models.enums import Severity


def make_ctx(df):
    ctx = FileContext(file_path=Path("x.csv"), original_filename="x.csv", file_size_bytes=100)
    ctx.dataframe = df
    return ctx

def test_amounts_unconfigured():
    ctx = make_ctx(pd.DataFrame({"a": ["1"]}))
    findings = AmountsAddUpCheck().execute(ctx, CheckConfig())
    assert findings[0].severity == Severity.INFO

def test_amounts_match():
    df = pd.DataFrame({"price": ["10.00", "5.00"], "qty": ["2", "4"], "total": ["20.00", "20.00"]})
    ctx = make_ctx(df)
    config = CheckConfig(price_column="price", quantity_column="qty", total_column="total")
    assert AmountsAddUpCheck().execute(ctx, config) == []

def test_amounts_mismatch():
    df = pd.DataFrame({"price": ["10.00", "5.00"], "qty": ["2", "4"], "total": ["20.00", "25.00"]})
    ctx = make_ctx(df)
    config = CheckConfig(price_column="price", quantity_column="qty", total_column="total")
    findings = AmountsAddUpCheck().execute(ctx, config)
    assert len(findings) == 1 and findings[0].details["mismatch_count"] == 1
