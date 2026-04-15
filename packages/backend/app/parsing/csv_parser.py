from collections import Counter

import pandas as pd

from app.models.file_context import FileContext


_CANDIDATE_DELIMITERS = [";", ",", "\t"]


def _detect_delimiter(file_path, encoding: str | None) -> str:
    """Auto-detect delimiter by counting occurrences in the first 20 lines.

    Semicolons are common in Dutch CSV files so they are included as a
    candidate alongside commas and tabs.
    """
    enc = encoding or "utf-8"
    counts: Counter[str] = Counter()

    with open(file_path, encoding=enc, errors="replace") as f:
        for i, line in enumerate(f):
            if i >= 20:
                break
            for delim in _CANDIDATE_DELIMITERS:
                counts[delim] += line.count(delim)

    if not counts:
        return ","

    return counts.most_common(1)[0][0]


def parse_csv(ctx: FileContext) -> None:
    """Parse a CSV file into *ctx* (in-place).

    - Auto-detects the delimiter from the first 20 lines.
    - Reads all values as strings (``dtype=str``, ``keep_default_na=False``).
    - Stores the resulting DataFrame in ``ctx.dataframe`` and the detected
      delimiter in ``ctx.delimiter``.
    """
    delimiter = _detect_delimiter(ctx.file_path, ctx.encoding)
    ctx.delimiter = delimiter

    ctx.dataframe = pd.read_csv(
        ctx.file_path,
        sep=delimiter,
        dtype=str,
        keep_default_na=False,
        encoding=ctx.encoding or "utf-8",
    )
