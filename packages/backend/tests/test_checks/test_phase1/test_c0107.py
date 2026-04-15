from pathlib import Path

from app.checks.phase1_file.c0107_file_size import FileSizeCheck
from app.models.file_context import FileContext
from app.models.check_config import CheckConfig
from app.models.enums import Severity


def test_file_within_size_limit(tmp_path: Path):
    f = tmp_path / "small.csv"
    f.write_text("a;b;c\n1;2;3\n")
    ctx = FileContext(
        file_path=f,
        original_filename="small.csv",
        file_size_bytes=f.stat().st_size,
    )
    check = FileSizeCheck()
    findings = check.execute(ctx, CheckConfig(max_file_size_mb=50))

    assert len(findings) == 1
    assert findings[0].severity == Severity.INFO


def test_file_exceeds_size_limit(tmp_path: Path):
    f = tmp_path / "big.csv"
    f.write_text("a;b;c\n1;2;3\n")
    ctx = FileContext(
        file_path=f,
        original_filename="big.csv",
        file_size_bytes=f.stat().st_size,
    )
    check = FileSizeCheck()
    # Set max to 0 MB so any file exceeds it
    findings = check.execute(ctx, CheckConfig(max_file_size_mb=0))

    assert len(findings) == 1
    assert findings[0].severity == Severity.ERROR
    assert "exceeds" in findings[0].description.lower()


def test_exact_limit_boundary(tmp_path: Path):
    f = tmp_path / "exact.csv"
    f.write_text("x")
    ctx = FileContext(
        file_path=f,
        original_filename="exact.csv",
        file_size_bytes=1,
    )
    check = FileSizeCheck()
    # 1 byte is within 50 MB
    findings = check.execute(ctx, CheckConfig(max_file_size_mb=50))

    assert findings[0].severity == Severity.INFO
