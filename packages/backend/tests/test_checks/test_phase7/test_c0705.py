from pathlib import Path
import pandas as pd
from app.checks.phase7_ai.c0705_quality_score import QualityScoreCheck
from app.models.file_context import FileContext
from app.models.check_config import CheckConfig
from app.models.enums import Severity


def make_ctx(findings=None):
    ctx = FileContext(file_path=Path("x.csv"), original_filename="x.csv", file_size_bytes=100)
    ctx.dataframe = pd.DataFrame({"a": ["1"]})
    ctx.metadata["all_findings"] = findings or []
    return ctx

def test_no_findings_scores_100():
    findings = QualityScoreCheck().execute(make_ctx([]), CheckConfig())
    assert findings[0].details["score"] == 100

def test_warnings_deduct():
    f = {"severity": "WARNING"}
    findings = QualityScoreCheck().execute(make_ctx([f, f]), CheckConfig())
    assert findings[0].details["score"] == 90

def test_errors_deduct():
    f = {"severity": "ERROR"}
    findings = QualityScoreCheck().execute(make_ctx([f, f]), CheckConfig())
    assert findings[0].details["score"] == 60

def test_score_floor_zero():
    findings_list = [{"severity": "ERROR"}] * 10
    findings = QualityScoreCheck().execute(make_ctx(findings_list), CheckConfig())
    assert findings[0].details["score"] == 0
