from pathlib import Path

import pytest

from app.models.enums import FileFormat
from app.models.file_context import FileContext
from app.parsing.xml_parser import parse_xml


def _make_ctx(file_path: Path) -> FileContext:
    return FileContext(
        file_path=file_path,
        original_filename=file_path.name,
        file_size_bytes=file_path.stat().st_size,
        format=FileFormat.XML,
        encoding="utf-8",
    )


class TestXmlParser:
    def test_valid_xml(self, fixtures_dir: Path):
        ctx = _make_ctx(fixtures_dir / "valid.xml")
        parse_xml(ctx)
        assert ctx.raw_xml_tree is not None
        assert ctx.dataframe is not None
        assert len(ctx.dataframe) == 5
        assert list(ctx.dataframe.columns) == ["naam", "bedrag", "datum"]

    def test_xml_values(self, fixtures_dir: Path):
        ctx = _make_ctx(fixtures_dir / "valid.xml")
        parse_xml(ctx)
        assert ctx.dataframe.iloc[0]["naam"] == "Jan Jansen"
        assert ctx.dataframe.iloc[0]["bedrag"] == "1234.56"

    def test_empty_root(self, tmp_path: Path):
        """An XML with an empty root should not produce a dataframe."""
        f = tmp_path / "empty.xml"
        f.write_text('<?xml version="1.0"?><root/>')
        ctx = _make_ctx(f)
        parse_xml(ctx)
        assert ctx.raw_xml_tree is not None
        assert ctx.dataframe is None

    def test_mixed_children(self, tmp_path: Path):
        """Should pick the most frequent child tag as repeating element."""
        f = tmp_path / "mixed.xml"
        f.write_text(
            '<?xml version="1.0"?>'
            "<root>"
            "<meta><info>test</info></meta>"
            "<item><naam>A</naam></item>"
            "<item><naam>B</naam></item>"
            "<item><naam>C</naam></item>"
            "</root>"
        )
        ctx = _make_ctx(f)
        parse_xml(ctx)
        assert ctx.dataframe is not None
        assert len(ctx.dataframe) == 3
        assert list(ctx.dataframe.columns) == ["naam"]
