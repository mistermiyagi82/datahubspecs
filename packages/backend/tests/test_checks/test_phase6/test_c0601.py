from pathlib import Path
import pandas as pd
from app.checks.phase6_statistical.c0601_outlier_detection import OutlierDetectionCheck
from app.models.file_context import FileContext
from app.models.check_config import CheckConfig
from app.models.enums import Severity


def make_ctx(df, col_types=None):
    ctx = FileContext(file_path=Path("x.csv"), original_filename="x.csv", file_size_bytes=100)
    ctx.dataframe = df
    ctx.column_types = col_types or {}
    return ctx

def test_outlier_iqr_detects():
    # Normally distributed cluster 1-20, with extreme outlier 1000
    vals = list(range(1, 21)) + [1000]
    df = pd.DataFrame({"val": [str(v) for v in vals]})
    ctx = make_ctx(df, {"val": "float"})
    findings = OutlierDetectionCheck().execute(ctx, CheckConfig())
    assert any(f.severity == Severity.WARNING for f in findings)

def test_no_outliers():
    vals = list(range(20))
    df = pd.DataFrame({"val": [str(v) for v in vals]})
    ctx = make_ctx(df, {"val": "float"})
    assert OutlierDetectionCheck().execute(ctx, CheckConfig()) == []

def test_skips_small_column():
    df = pd.DataFrame({"val": ["1", "2", "3"]})
    ctx = make_ctx(df, {"val": "float"})
    assert OutlierDetectionCheck().execute(ctx, CheckConfig()) == []
