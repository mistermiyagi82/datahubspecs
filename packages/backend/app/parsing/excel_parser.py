import openpyxl
import pandas as pd

from app.models.file_context import FileContext


def parse_excel(ctx: FileContext) -> None:
    """Parse an Excel (.xlsx) file into *ctx* (in-place).

    - Loads with ``data_only=True`` to get cell values (resolving formulas).
    - Also loads with ``data_only=False`` to detect formulas, stored in
      ``ctx.metadata["formulas"]`` as ``{sheet: {cell: formula}}``.
    - Sets ``ctx.dataframe`` to the first (active) sheet and ``ctx.sheets``
      to a dict of all sheet DataFrames.
    """
    file_path = str(ctx.file_path)

    # Load all sheets as DataFrames (values only)
    all_sheets = pd.read_excel(
        file_path,
        sheet_name=None,
        engine="openpyxl",
        dtype=str,
        keep_default_na=False,
    )
    ctx.sheets = all_sheets

    # Set the first sheet as the primary dataframe
    first_sheet_name = next(iter(all_sheets))
    ctx.dataframe = all_sheets[first_sheet_name]

    # Detect formulas by loading with data_only=False
    wb = openpyxl.load_workbook(file_path, data_only=False)
    formulas: dict[str, dict[str, str]] = {}

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        sheet_formulas: dict[str, str] = {}
        for row in ws.iter_rows():
            for cell in row:
                if isinstance(cell.value, str) and cell.value.startswith("="):
                    sheet_formulas[cell.coordinate] = cell.value
        if sheet_formulas:
            formulas[sheet_name] = sheet_formulas

    ctx.metadata["formulas"] = formulas
    wb.close()
