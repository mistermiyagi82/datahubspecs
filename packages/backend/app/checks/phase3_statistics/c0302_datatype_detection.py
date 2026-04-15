import pandas as pd

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity

_BOOLEAN_VALUES = {"true", "false", "yes", "no", "1", "0", "ja", "nee"}


def _detect_type(series: pd.Series) -> str:
    """Detect the dominant type of a pandas Series."""
    # Drop nulls and empty strings for detection
    cleaned = series.dropna()
    cleaned = cleaned[cleaned.apply(lambda v: not (isinstance(v, str) and v.strip() == ""))]

    if len(cleaned) == 0:
        return "string"

    # Try integer
    numeric = pd.to_numeric(cleaned, errors="coerce")
    numeric_valid_ratio = numeric.notna().sum() / len(cleaned)
    if numeric_valid_ratio >= 0.9:
        # Check if all valid numerics are integers
        valid_nums = numeric.dropna()
        if (valid_nums == valid_nums.astype("int64", errors="ignore")).all():
            try:
                valid_nums.astype("int64")
                return "integer"
            except (ValueError, OverflowError):
                pass
        return "float"

    # Try date
    date_parsed = pd.to_datetime(cleaned, errors="coerce")
    date_valid_ratio = date_parsed.notna().sum() / len(cleaned)
    if date_valid_ratio >= 0.9:
        return "date"

    # Try boolean
    lower_vals = cleaned.apply(lambda v: str(v).strip().lower())
    bool_ratio = lower_vals.isin(_BOOLEAN_VALUES).sum() / len(cleaned)
    if bool_ratio >= 0.9:
        return "boolean"

    return "string"


class DatatypeDetectionCheck(BaseCheck):
    check_id = "3.2"
    name = "Datatypedetectie"
    phase = 3
    description = "Detect the dominant data type for each column"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe
        column_types: dict[str, str] = {}

        for col in df.columns:
            col_str = str(col)
            detected = _detect_type(df[col])
            column_types[col_str] = detected
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                column=col_str,
                description=f"Column '{col_str}' detected as type '{detected}'",
                details={"column": col_str, "detected_type": detected},
            ))

        ctx.column_types = column_types

        return findings
