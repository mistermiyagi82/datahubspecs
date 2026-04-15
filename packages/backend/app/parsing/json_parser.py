import json

import pandas as pd

from app.models.file_context import FileContext


def parse_json(ctx: FileContext) -> None:
    """Parse a JSON file into *ctx* (in-place).

    - Loads the JSON and stores it in ``ctx.raw_json``.
    - If the top-level value is a list of dicts, also normalises it into
      ``ctx.dataframe`` via ``pd.json_normalize``.
    """
    enc = ctx.encoding or "utf-8"

    with open(ctx.file_path, encoding=enc) as f:
        data = json.load(f)

    ctx.raw_json = data

    if isinstance(data, list) and data and isinstance(data[0], dict):
        ctx.dataframe = pd.json_normalize(data)
