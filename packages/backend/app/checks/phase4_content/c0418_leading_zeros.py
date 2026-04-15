from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity


class LeadingZerosCheck(BaseCheck):
    check_id = "4.18"
    name = "Voorloopnullen"
    phase = 4
    description = "Detect string columns where leading zeros may have been stripped"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe

        # Only inspect string columns
        string_cols = [
            col for col in df.columns
            if ctx.column_types.get(str(col)) == "string"
        ]

        # Fall back if no type info: use object dtype columns
        if not string_cols and not ctx.column_types:
            string_cols = list(df.select_dtypes(include=["object"]).columns)

        for col in string_cols:
            col_str = str(col)
            series = df[col].dropna().apply(lambda v: str(v).strip())
            series = series[series != ""]

            if len(series) < 2:
                continue

            # Check if values look like numeric codes (only digits)
            digit_only = series[series.str.match(r"^\d+$")]
            if len(digit_only) < len(series) * 0.8:
                continue  # Not mostly digit-only codes

            lengths = digit_only.str.len()
            # Check if majority have the same length (suggesting a fixed-width code)
            most_common_len = lengths.mode()
            if len(most_common_len) == 0:
                continue

            expected_len = int(most_common_len.iloc[0])
            if expected_len < 2:
                continue  # Too short to be a code with leading zeros

            # Detect values shorter than expected (possible stripped leading zeros)
            shorter = digit_only[lengths < expected_len]
            if len(shorter) > 0 and len(shorter) < len(digit_only) * 0.5:
                example_rows = [int(i) for i in shorter.index[:5].tolist()]
                example_vals = shorter.tolist()[:5]
                findings.append(Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    column=col_str,
                    description=(
                        f"Column '{col_str}' may have lost leading zeros: "
                        f"{len(shorter)} value(s) are shorter than the expected {expected_len} characters"
                    ),
                    details={
                        "column": col_str,
                        "expected_length": expected_len,
                        "short_value_count": len(shorter),
                        "example_values": example_vals,
                        "example_rows": example_rows,
                    },
                ))

        if not findings:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No leading zero issues detected",
                details={},
            ))

        return findings
