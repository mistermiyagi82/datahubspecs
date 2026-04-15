from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity


class MostFrequentValuesCheck(BaseCheck):
    check_id = "3.4"
    name = "Meest voorkomende waarden"
    phase = 3
    description = "Compute top-5 most frequent values per column (informational)"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe
        top_values: dict[str, list[dict]] = {}

        for col in df.columns:
            col_str = str(col)
            value_counts = df[col].value_counts(dropna=False).head(5)
            top = [
                {"value": str(v) if v == v else None, "count": int(c)}
                for v, c in value_counts.items()
            ]
            top_values[col_str] = top

        ctx.metadata["top_values"] = top_values

        findings.append(Finding(
            severity=Severity.INFO,
            check_id=self.check_id,
            description=f"Top-5 most frequent values computed for {len(top_values)} columns",
            details={"top_values": top_values},
        ))

        return findings
