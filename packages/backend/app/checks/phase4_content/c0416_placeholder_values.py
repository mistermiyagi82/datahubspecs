import re

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity

_PLACEHOLDER_PATTERNS = [
    re.compile(r"^test$", re.IGNORECASE),
    re.compile(r"^todo$", re.IGNORECASE),
    re.compile(r"^xxx+$", re.IGNORECASE),
    re.compile(r"^n/?a$", re.IGNORECASE),
    re.compile(r"^null$", re.IGNORECASE),
    re.compile(r"^0{4,}$"),         # 0000, 00000, etc.
    re.compile(r"^12345$"),
    re.compile(r"^123456$"),
    re.compile(r"^1234567$"),
    re.compile(r"^test\d*$", re.IGNORECASE),
    re.compile(r"^dummy$", re.IGNORECASE),
    re.compile(r"^example$", re.IGNORECASE),
    re.compile(r"^placeholder$", re.IGNORECASE),
]


def _is_placeholder(value: str) -> bool:
    v = value.strip()
    return any(p.match(v) for p in _PLACEHOLDER_PATTERNS)


class PlaceholderValuesCheck(BaseCheck):
    check_id = "4.16"
    name = "Plaatshouderwaarden"
    phase = 4
    description = "Detect common placeholder or test values in the dataset"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe

        for col in df.columns:
            col_str = str(col)
            series = df[col].dropna()
            str_series = series.apply(lambda v: str(v))

            placeholder_mask = str_series.apply(_is_placeholder)
            placeholder_rows = series.index[placeholder_mask].tolist()

            if len(placeholder_rows) > 0:
                example_rows = [int(i) for i in placeholder_rows[:10]]
                unique_vals = [str(v) for v in series[placeholder_mask].unique()[:5]]
                findings.append(Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    column=col_str,
                    description=f"Column '{col_str}' contains {len(placeholder_rows)} placeholder/test value(s)",
                    details={
                        "column": col_str,
                        "placeholder_count": len(placeholder_rows),
                        "example_values": unique_vals,
                        "example_rows": example_rows,
                    },
                ))

        if not findings:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No placeholder or test values detected",
                details={},
            ))

        return findings
