from pathlib import Path
import pandas as pd
from app.checks.phase6_statistical.c0606_homogeneity import HomogeneityCheck
from app.models.file_context import FileContext
from app.models.check_config import CheckConfig
from app.models.enums import Severity


def make_ctx(df, col_types=None):
    ctx = FileContext(file_path=Path("x.csv"), original_filename="x.csv", file_size_bytes=100)
    ctx.dataframe = df
    ctx.column_types = col_types or {}
    return ctx

def test_homogeneous_column_warns():
    df = pd.DataFrame({"status": ["active"] * 9 + ["inactive"]})
    ctx = make_ctx(df, {"status": "string"})
    findings = HomogeneityCheck().execute(ctx, CheckConfig(homogeneity_threshold=0.8))
    assert any(f.severity == Severity.WARNING for f in findings)

def test_diverse_column_is_info():
    df = pd.DataFrame({"cat": ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j"]})
    ctx = make_ctx(df, {"cat": "string"})
    findings = HomogeneityCheck().execute(ctx, CheckConfig(homogeneity_threshold=0.8))
    assert all(f.severity == Severity.INFO for f in findings)
