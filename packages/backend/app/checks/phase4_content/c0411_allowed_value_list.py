from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity


class AllowedValueListCheck(BaseCheck):
    check_id = "4.11"
    name = "Toegestane waardelijst"
    phase = 4
    description = "Check that column values are within a configured allowed list"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        if not config.column_rules:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No column_rules configured for allowed value validation",
                details={},
            ))
            return findings

        df = ctx.dataframe
        col_names = [str(c) for c in df.columns]
        checked_any = False

        for col, rule in config.column_rules.items():
            if rule.allowed_values is None:
                continue
            if col not in col_names:
                continue
            checked_any = True

            allowed_set = set(rule.allowed_values)
            series = df[col].dropna()
            invalid_mask = ~series.apply(lambda v: str(v) in allowed_set)
            invalid_values = series[invalid_mask]

            if len(invalid_values) > 0:
                example_rows = [int(i) for i in invalid_values.index[:10].tolist()]
                unique_invalid = [str(v) for v in invalid_values.unique()[:10]]
                findings.append(Finding(
                    severity=Severity.ERROR,
                    check_id=self.check_id,
                    column=col,
                    description=f"Column '{col}' has {len(invalid_values)} value(s) outside the allowed list",
                    details={
                        "column": col,
                        "invalid_count": len(invalid_values),
                        "example_invalid_values": unique_invalid,
                        "example_rows": example_rows,
                        "allowed_values": rule.allowed_values,
                    },
                ))
            else:
                findings.append(Finding(
                    severity=Severity.INFO,
                    check_id=self.check_id,
                    column=col,
                    description=f"All values in column '{col}' are within the allowed list",
                    details={"column": col},
                ))

        if not checked_any:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No columns have allowed_values configured",
                details={},
            ))

        return findings
