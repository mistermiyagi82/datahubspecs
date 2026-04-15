from pathlib import Path

import openpyxl
import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def fixtures_dir() -> Path:
    return FIXTURES_DIR


@pytest.fixture
def excel_file(tmp_path: Path) -> Path:
    """Generate a test .xlsx file with values and a formula."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Data"
    ws.append(["naam", "bedrag", "datum"])
    ws.append(["Jan Jansen", "1234.56", "2024-01-15"])
    ws.append(["Piet Pietersen", "789.00", "2024-02-20"])
    ws.append(["Klaas de Groot", "456.78", "2024-03-10"])
    ws.append(["Marie van Dijk", "2345.67", "2024-04-05"])
    ws.append(["Anna Bakker", "890.12", "2024-05-25"])
    ws["D1"] = "totaal"
    ws["D2"] = "=SUM(B2:B6)"
    ws2 = wb.create_sheet("Summary")
    ws2.append(["count"])
    ws2.append([5])
    path = tmp_path / "test.xlsx"
    wb.save(path)
    wb.close()
    return path
