import pandas as pd

from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.enums import Severity
from app.models.file_context import FileContext
from app.models.finding import Finding


class AmountsAddUpCheck(BaseCheck):
    check_id = "5.2"
    name = "Bedragen kloppen"
    phase = 5
    description = "Prijs × aantal moet gelijk zijn aan totaal"

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        if not config.price_column or not config.quantity_column or not config.total_column:
            return [Finding(severity=Severity.INFO, check_id=self.check_id,
                description="Bedragencontrole niet geconfigureerd")]
        if ctx.dataframe is None:
            return []
        df = ctx.dataframe
        for col in [config.price_column, config.quantity_column, config.total_column]:
            if col not in df.columns:
                return [Finding(severity=Severity.WARNING, check_id=self.check_id,
                    description=f"Geconfigureerde kolom niet gevonden: '{col}'")]
        price = pd.to_numeric(df[config.price_column].str.replace(",", "."), errors="coerce")
        qty = pd.to_numeric(df[config.quantity_column].str.replace(",", "."), errors="coerce")
        total = pd.to_numeric(df[config.total_column].str.replace(",", "."), errors="coerce")
        mask = price.notna() & qty.notna() & total.notna()
        mismatches = df.index[mask & ((price * qty).round(2) - total.round(2)).abs() > 0.01].tolist()
        if not mismatches:
            return []
        return [Finding(severity=Severity.WARNING, check_id=self.check_id,
            description=f"{len(mismatches)} rijen: prijs × aantal komt niet overeen met totaal",
            details={"price_column": config.price_column, "quantity_column": config.quantity_column,
                     "total_column": config.total_column, "mismatch_count": len(mismatches)},
            rows=[int(r) for r in mismatches[:50]])]
