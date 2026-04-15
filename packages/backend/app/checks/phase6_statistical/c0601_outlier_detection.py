import pandas as pd

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.enums import Severity
from app.models.file_context import FileContext
from app.models.finding import Finding


class OutlierDetectionCheck(BaseCheck):
    check_id = "6.1"
    name = "Uitbijterdetectie"
    phase = 6
    description = "Detecteert statistische uitbijters in numerieke kolommen"

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        if ctx.dataframe is None:
            return []
        findings: list[Finding] = []
        numeric_cols = [col for col, typ in ctx.column_types.items() if typ in ("integer", "float")]
        if not numeric_cols:
            numeric_cols = list(ctx.dataframe.select_dtypes(include="number").columns)
        for col in numeric_cols:
            if col not in ctx.dataframe.columns:
                continue
            series = pd.to_numeric(ctx.dataframe[col], errors="coerce").dropna()
            if len(series) < 10:
                continue
            if config.outlier_method == "stddev":
                mean, std = series.mean(), series.std()
                if std == 0:
                    continue
                mask = (series - mean).abs() > 3 * std
            else:
                q1, q3 = series.quantile(0.25), series.quantile(0.75)
                iqr = q3 - q1
                if iqr == 0:
                    continue
                mask = (series < q1 - 1.5 * iqr) | (series > q3 + 1.5 * iqr)
            outlier_idx = series[mask].index.tolist()
            if not outlier_idx:
                continue
            findings.append(Finding(severity=Severity.WARNING, check_id=self.check_id, column=col,
                description=f"Kolom '{col}': {len(outlier_idx)} uitbijters gevonden",
                details={"method": config.outlier_method, "outlier_count": len(outlier_idx)},
                rows=[int(r) for r in outlier_idx[:50]]))
        return findings
