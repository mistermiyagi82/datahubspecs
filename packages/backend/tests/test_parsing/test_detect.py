from pathlib import Path

import pytest

from app.models.enums import FileFormat
from app.parsing.detect import detect_format


class TestDetectFormat:
    def test_xlsx_magic_bytes(self, excel_file: Path):
        result = detect_format(excel_file, "data.xlsx")
        assert result == FileFormat.EXCEL

    def test_xlsx_magic_bytes_ignores_extension(self, excel_file: Path):
        """Magic bytes should win even if extension is wrong."""
        result = detect_format(excel_file, "data.csv")
        assert result == FileFormat.EXCEL

    def test_xml_magic_bytes(self, fixtures_dir: Path):
        result = detect_format(fixtures_dir / "valid.xml", "data.xml")
        assert result == FileFormat.XML

    def test_json_magic_bytes(self, fixtures_dir: Path):
        result = detect_format(fixtures_dir / "valid.json", "data.json")
        assert result == FileFormat.JSON

    def test_csv_extension_fallback(self, fixtures_dir: Path):
        result = detect_format(fixtures_dir / "valid.csv", "data.csv")
        assert result == FileFormat.CSV

    def test_txt_extension_fallback(self, fixtures_dir: Path):
        result = detect_format(fixtures_dir / "valid.csv", "data.txt")
        assert result == FileFormat.CSV

    def test_unknown_extension(self, tmp_path: Path):
        f = tmp_path / "data.xyz"
        f.write_text("random content")
        result = detect_format(f, "data.xyz")
        assert result == FileFormat.UNKNOWN

    def test_json_with_whitespace(self, tmp_path: Path):
        """JSON detection should handle leading whitespace."""
        f = tmp_path / "data.json"
        f.write_text("  \n  [1, 2, 3]")
        result = detect_format(f, "data.json")
        assert result == FileFormat.JSON
