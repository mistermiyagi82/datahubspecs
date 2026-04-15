from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.enums import Severity
from app.models.file_context import FileContext
from app.models.finding import Finding


class HomogeneityCheck(BaseCheck):
    check_id = "6.6"
    name = "Kolomhomogeniteit"
    phase = 6
    description = "Detecteert kolommen met een sterk dominante waarde"

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        if ctx.dataframe is None:
            return []
        findings: list[Finding] = []
        string_cols = [col for col, typ in ctx.column_types.items() if typ == "string"]
        if not string_cols:
            string_cols = list(ctx.dataframe.select_dtypes(include="object").columns)
        for col in string_cols:
            if col not in ctx.dataframe.columns:
                continue
            series = ctx.dataframe[col].dropna()
            if len(series) < 5:
                continue
            counts = series.value_counts()
            top_value, top_freq = counts.index[0], counts.iloc[0] / len(series)
            sev = Severity.WARNING if top_freq >= config.homogeneity_threshold else Severity.INFO
            findings.append(Finding(severity=sev, check_id=self.check_id, column=col,
                description=f"Kolom '{col}': '{top_value}' komt voor in {top_freq:.1%} van de rijen",
                details={"dominant_value": str(top_value), "frequency": round(top_freq, 4),
                         "threshold": config.homogeneity_threshold}))
        return findings
