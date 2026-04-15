from pathlib import Path

import openpyxl
import pytest

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


@pytest.fixture
def fixtures_dir() -> Path:
    return FIXTURES


@pytest.fixture
def xlsx_file(tmp_path: Path) -> Path:
    """Generate a minimal .xlsx file for testing."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    ws.append(["naam", "bedrag", "datum"])
    ws.append(["Jan Jansen", "1250.00", "2025-01-15"])
    ws.append(["Piet de Vries", "890.50", "2025-02-20"])
    ws.append(["Maria van Dijk", "3400.75", "2025-03-10"])
    ws.append(["Klaas Bakker", "125.25", "2025-04-05"])
    ws.append(["Sophie Mulder", "2100.00", "2025-05-12"])

    # Add a formula cell to test formula detection
    ws["D1"] = "totaal"
    ws["D2"] = "=B2+100"

    fp = tmp_path / "valid.xlsx"
    wb.save(fp)
    wb.close()
    return fp
