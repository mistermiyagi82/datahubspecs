import json
from pathlib import Path

import pytest

from app.models.enums import FileFormat
from app.models.file_context import FileContext
from app.parsing.json_parser import parse_json


def _make_ctx(file_path: Path) -> FileContext:
    return FileContext(
        file_path=file_path,
        original_filename=file_path.name,
        file_size_bytes=file_path.stat().st_size,
        format=FileFormat.JSON,
        encoding="utf-8",
    )


class TestJsonParser:
    def test_array_of_dicts(self, fixtures_dir: Path):
        ctx = _make_ctx(fixtures_dir / "valid.json")
        parse_json(ctx)
        assert ctx.raw_json is not None
        assert isinstance(ctx.raw_json, list)
        assert len(ctx.raw_json) == 5
        assert ctx.dataframe is not None
        assert len(ctx.dataframe) == 5
        assert "naam" in ctx.dataframe.columns

    def test_single_object(self, tmp_path: Path):
        """A single dict should be stored in raw_json but no dataframe."""
        f = tmp_path / "obj.json"
        f.write_text(json.dumps({"key": "value"}))
        ctx = _make_ctx(f)
        parse_json(ctx)
        assert ctx.raw_json == {"key": "value"}
        assert ctx.dataframe is None

    def test_array_of_scalars(self, tmp_path: Path):
        """An array of non-dicts should not produce a dataframe."""
        f = tmp_path / "arr.json"
        f.write_text(json.dumps([1, 2, 3]))
        ctx = _make_ctx(f)
        parse_json(ctx)
        assert ctx.raw_json == [1, 2, 3]
        assert ctx.dataframe is None

    def test_nested_json_normalize(self, tmp_path: Path):
        """Nested dicts should be flattened by json_normalize."""
        data = [{"naam": "Jan", "adres": {"stad": "Amsterdam", "postcode": "1000AA"}}]
        f = tmp_path / "nested.json"
        f.write_text(json.dumps(data))
        ctx = _make_ctx(f)
        parse_json(ctx)
        assert ctx.dataframe is not None
        assert "adres.stad" in ctx.dataframe.columns
