import pandas as pd
import pytest

from app.checks.phase2_structure.c0202_consistent_column_count import (
    ConsistentColumnCountCheck,
)
from app.models.check_config import CheckConfig
from app.models.enums import Severity, FileFormat
from app.models.file_context import FileContext


@pytest.fixture
def check():
    return ConsistentColumnCountCheck()


@pytest.fixture
def config():
    return CheckConfig()


class TestConsistentColumnCount:
    def test_consistent_csv(self, check, config, tmp_path):
        csv_content = "name,age,city\nAlice,30,Amsterdam\nBob,25,Rotterdam\n"
        file_path = tmp_path / "consistent.csv"
        file_path.write_text(csv_content)

        ctx = FileContext(
            file_path=file_path,
            original_filename="consistent.csv",
            file_size_bytes=len(csv_content),
            format=FileFormat.CSV,
            encoding="utf-8",
            delimiter=",",
        )

        findings = check.execute(ctx, config)

        assert len(findings) == 1
        assert findings[0].severity == Severity.INFO

    def test_inconsistent_csv(self, check, config, tmp_path):
        csv_content = "name,age,city\nAlice,30\nBob,25,Rotterdam,extra\n"
        file_path = tmp_path / "inconsistent.csv"
        file_path.write_text(csv_content)

        ctx = FileContext(
            file_path=file_path,
            original_filename="inconsistent.csv",
            file_size_bytes=len(csv_content),
            format=FileFormat.CSV,
            encoding="utf-8",
            delimiter=",",
        )

        findings = check.execute(ctx, config)

        assert len(findings) == 1
        assert findings[0].severity == Severity.WARNING
        assert 2 in findings[0].rows  # row 2 (Alice,30) has fewer columns
        assert 3 in findings[0].rows  # row 3 has extra column

    def test_empty_file(self, check, config, tmp_path):
        file_path = tmp_path / "empty.csv"
        file_path.write_text("")

        ctx = FileContext(
            file_path=file_path,
            original_filename="empty.csv",
            file_size_bytes=0,
            format=FileFormat.CSV,
            encoding="utf-8",
            delimiter=",",
        )

        findings = check.execute(ctx, config)
        # Should handle gracefully (no lines)
        assert len(findings) == 0
