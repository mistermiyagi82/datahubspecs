from pathlib import Path

from app.checks.phase1_file.c0103_not_empty import NotEmptyCheck
from app.models.file_context import FileContext
from app.models.check_config import CheckConfig
from app.models.enums import Severity


def test_empty_file(tmp_path: Path):
    f = tmp_path / "empty.csv"
    f.write_text("")
    ctx = FileContext(
        file_path=f,
        original_filename="empty.csv",
        file_size_bytes=0,
    )
    check = NotEmptyCheck()
    findings = check.execute(ctx, CheckConfig())

    assert len(findings) == 1
    assert findings[0].severity == Severity.ERROR
    assert "empty" in findings[0].description.lower()


def test_whitespace_only_file(tmp_path: Path):
    f = tmp_path / "whitespace.csv"
    f.write_text("   \n\n  \t  \n")
    ctx = FileContext(
        file_path=f,
        original_filename="whitespace.csv",
        file_size_bytes=f.stat().st_size,
    )
    check = NotEmptyCheck()
    findings = check.execute(ctx, CheckConfig())

    assert len(findings) == 1
    assert findings[0].severity == Severity.ERROR


def test_non_empty_file(tmp_path: Path):
    f = tmp_path / "valid.csv"
    f.write_text("a;b;c\n1;2;3\n")
    ctx = FileContext(
        file_path=f,
        original_filename="valid.csv",
        file_size_bytes=f.stat().st_size,
    )
    check = NotEmptyCheck()
    findings = check.execute(ctx, CheckConfig())

    assert len(findings) == 1
    assert findings[0].severity == Severity.INFO
