from pathlib import Path

from app.checks.phase1_file.c0101_file_exists import FileExistsCheck
from app.models.file_context import FileContext
from app.models.check_config import CheckConfig
from app.models.enums import Severity


def test_file_exists_with_existing_file(tmp_path: Path):
    f = tmp_path / "test.csv"
    f.write_text("hello")
    ctx = FileContext(
        file_path=f,
        original_filename="test.csv",
        file_size_bytes=f.stat().st_size,
    )
    check = FileExistsCheck()
    findings = check.execute(ctx, CheckConfig())

    assert len(findings) == 1
    assert findings[0].severity == Severity.INFO


def test_file_exists_with_nonexistent_file(tmp_path: Path):
    ctx = FileContext(
        file_path=tmp_path / "does_not_exist.csv",
        original_filename="does_not_exist.csv",
        file_size_bytes=0,
    )
    check = FileExistsCheck()
    findings = check.execute(ctx, CheckConfig())

    assert len(findings) == 1
    assert findings[0].severity == Severity.ERROR


def test_file_exists_with_directory(tmp_path: Path):
    ctx = FileContext(
        file_path=tmp_path,
        original_filename="somedir",
        file_size_bytes=0,
    )
    check = FileExistsCheck()
    findings = check.execute(ctx, CheckConfig())

    assert len(findings) == 1
    assert findings[0].severity == Severity.ERROR
