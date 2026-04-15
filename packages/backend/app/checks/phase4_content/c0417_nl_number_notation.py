import re

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity

# Dutch notation: 1.234,56 (dot as thousands separator, comma as decimal)
_NL_NUMBER = re.compile(r"^\-?\d{1,3}(\.\d{3})*,\d+$")
# International notation: 1,234.56 (comma as thousands separator, dot as decimal)
_INT_NUMBER = re.compile(r"^\-?\d{1,3}(,\d{3})*\.\d+$")


def _classify(value: str) -> str | None:
    v = value.strip()
    if _NL_NUMBER.match(v):
        return "nl"
    if _INT_NUMBER.match(v):
        return "intl"
    return None


class NlNumberNotationCheck(BaseCheck):
    check_id = "4.17"
    name = "Nederlandse getalnotatie"
    phase = 4
    description = "Detect Dutch vs international number notation and flag mixed usage"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe

        for col in df.columns:
            col_str = str(col)
            str_values = df[col].dropna().apply(lambda v: str(v))
            notations = str_values.apply(_classify).dropna()

            if len(notations) == 0:
                continue

            nl_count = int((notations == "nl").sum())
            intl_count = int((notations == "intl").sum())

            if nl_count > 0 and intl_count == 0:
                findings.append(Finding(
                    severity=Severity.INFO,
                    check_id=self.check_id,
                    column=col_str,
                    description=f"Column '{col_str}' uses Dutch number notation (comma decimal separator)",
                    details={"column": col_str, "notation": "dutch", "count": nl_count},
                ))
            elif nl_count > 0 and intl_count > 0:
                findings.append(Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    column=col_str,
                    description=f"Column '{col_str}' has mixed number notation: {nl_count} Dutch and {intl_count} international",
                    details={"column": col_str, "dutch_count": nl_count, "international_count": intl_count},
                ))

        if not findings:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No Dutch number notation detected",
                details={},
            ))

        return findings
