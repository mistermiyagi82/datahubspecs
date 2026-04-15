from pathlib import Path

from app.checks.phase1_file.c0102_format_recognition import FormatRecognitionCheck
from app.models.file_context import FileContext
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity


def test_csv_detection(tmp_path: Path):
    f = tmp_path / "data.csv"
    f.write_text("a;b;c\n1;2;3\n")
    ctx = FileContext(
        file_path=f,
        original_filename="data.csv",
        file_size_bytes=f.stat().st_size,
    )
    check = FormatRecognitionCheck()
    findings = check.execute(ctx, CheckConfig())

    assert ctx.format == FileFormat.CSV
    assert any(f.severity == Severity.INFO for f in findings)


def test_json_detection(tmp_path: Path):
    f = tmp_path / "data.json"
    f.write_text('[{"id": 1}]')
    ctx = FileContext(
        file_path=f,
        original_filename="data.json",
        file_size_bytes=f.stat().st_size,
    )
    check = FormatRecognitionCheck()
    findings = check.execute(ctx, CheckConfig())

    assert ctx.format == FileFormat.JSON
    assert any(f.severity == Severity.INFO for f in findings)


def test_unknown_format(tmp_path: Path):
    f = tmp_path / "data.xyz"
    f.write_bytes(b"\x00\x01\x02random bytes")
    ctx = FileContext(
        file_path=f,
        original_filename="data.xyz",
        file_size_bytes=f.stat().st_size,
    )
    check = FormatRecognitionCheck()
    findings = check.execute(ctx, CheckConfig())

    assert ctx.format == FileFormat.UNKNOWN
    assert any(f.severity == Severity.ERROR for f in findings)


def test_xml_detection(tmp_path: Path):
    f = tmp_path / "data.xml"
    f.write_text("<root><item>1</item></root>")
    ctx = FileContext(
        file_path=f,
        original_filename="data.xml",
        file_size_bytes=f.stat().st_size,
    )
    check = FormatRecognitionCheck()
    findings = check.execute(ctx, CheckConfig())

    assert ctx.format == FileFormat.XML
