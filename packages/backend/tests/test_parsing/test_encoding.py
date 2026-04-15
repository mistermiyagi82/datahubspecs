from pathlib import Path

import pytest

from app.util.encoding import detect_encoding


class TestDetectEncoding:
    def test_utf8(self, fixtures_dir: Path):
        result = detect_encoding(fixtures_dir / "valid.csv")
        assert result == "utf-8"

    def test_latin1(self, fixtures_dir: Path):
        result = detect_encoding(fixtures_dir / "latin1.csv")
        # Should detect as something compatible (latin-1, iso-8859-1, windows-1252)
        assert result in ("latin-1", "iso-8859-1", "windows-1252")

    def test_utf8_json(self, fixtures_dir: Path):
        result = detect_encoding(fixtures_dir / "valid.json")
        assert result == "utf-8"

    def test_utf8_xml(self, fixtures_dir: Path):
        result = detect_encoding(fixtures_dir / "valid.xml")
        assert result == "utf-8"
