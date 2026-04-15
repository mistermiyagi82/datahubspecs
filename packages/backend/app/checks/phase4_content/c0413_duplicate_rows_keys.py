from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity


class DuplicateRowsKeysCheck(BaseCheck):
    check_id = "4.13"
    name = "Dubbele rijen/sleutels"
    phase = 4
    description = "Detect duplicate rows and duplicate key column combinations"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe

        # Full row duplicates
        duplicated_mask = df.duplicated(keep=False)
        dup_count = int(duplicated_mask.sum())

        if dup_count > 0:
            example_rows = [int(i) for i in df.index[duplicated_mask].tolist()[:10]]
            findings.append(Finding(
                severity=Severity.WARNING,
                check_id=self.check_id,
                description=f"{dup_count} duplicate row(s) found",
                details={"duplicate_row_count": dup_count, "example_rows": example_rows},
            ))

        # Key column duplicates
        if config.key_columns:
            col_names = [str(c) for c in df.columns]
            present_key_cols = [col for col in config.key_columns if col in col_names]

            if present_key_cols:
                key_dup_mask = df.duplicated(subset=present_key_cols, keep=False)
                key_dup_count = int(key_dup_mask.sum())

                if key_dup_count > 0:
                    example_rows = [int(i) for i in df.index[key_dup_mask].tolist()[:10]]
                    findings.append(Finding(
                        severity=Severity.ERROR,
                        check_id=self.check_id,
                        description=f"{key_dup_count} duplicate key combination(s) found in columns {present_key_cols}",
                        details={
                            "key_columns": present_key_cols,
                            "duplicate_key_count": key_dup_count,
                            "example_rows": example_rows,
                        },
                    ))
                else:
                    findings.append(Finding(
                        severity=Severity.INFO,
                        check_id=self.check_id,
                        description=f"No duplicate key combinations in columns {present_key_cols}",
                        details={"key_columns": present_key_cols},
                    ))

        if not findings:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No duplicate rows detected",
                details={},
            ))

        return findings
