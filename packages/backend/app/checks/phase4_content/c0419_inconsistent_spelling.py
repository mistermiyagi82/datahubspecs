from app.checks.base import BaseCheck
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.enums import Severity

_MAX_UNIQUE_VALUES = 20


def _case_variants(values: list[str]) -> list[tuple[str, ...]]:
    """Group values that differ only by case."""
    groups: dict[str, list[str]] = {}
    for v in values:
        key = v.lower()
        groups.setdefault(key, []).append(v)
    return [tuple(sorted(set(vs))) for vs in groups.values() if len(set(vs)) > 1]


def _levenshtein(a: str, b: str) -> int:
    """Simple Levenshtein distance."""
    if len(a) < len(b):
        a, b = b, a
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a):
        curr = [i + 1]
        for j, cb in enumerate(b):
            curr.append(min(prev[j + 1] + 1, curr[j] + 1, prev[j] + (ca != cb)))
        prev = curr
    return prev[-1]


class InconsistentSpellingCheck(BaseCheck):
    check_id = "4.19"
    name = "Inconsistente spelling"
    phase = 4
    description = "Detect near-duplicate values in low-cardinality categorical columns"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        findings: list[Finding] = []

        if ctx.dataframe is None:
            return findings

        df = ctx.dataframe

        for col in df.columns:
            col_str = str(col)
            # Only inspect string columns
            if ctx.column_types and ctx.column_types.get(col_str) != "string":
                continue

            unique_vals = [str(v) for v in df[col].dropna().unique() if str(v).strip() != ""]
            if len(unique_vals) > _MAX_UNIQUE_VALUES or len(unique_vals) < 2:
                continue

            # Step 1: Case variants
            case_groups = _case_variants(unique_vals)

            # Step 2: Near-duplicates by Levenshtein (edit distance 1 or 2 for values >= 4 chars)
            near_dups: list[tuple[str, str]] = []
            checked: set[frozenset] = set()
            for i, a in enumerate(unique_vals):
                for b in unique_vals[i + 1:]:
                    pair = frozenset([a.lower(), b.lower()])
                    if pair in checked:
                        continue
                    checked.add(pair)
                    # Skip pairs already caught by case check
                    if a.lower() == b.lower():
                        continue
                    min_len = min(len(a), len(b))
                    if min_len < 4:
                        continue
                    dist = _levenshtein(a.lower(), b.lower())
                    max_dist = 1 if min_len < 8 else 2
                    if dist <= max_dist:
                        near_dups.append((a, b))

            all_issues: list[dict] = []
            for group in case_groups:
                all_issues.append({"type": "case_variant", "values": list(group)})
            for a, b in near_dups:
                all_issues.append({"type": "near_duplicate", "values": [a, b]})

            if all_issues:
                findings.append(Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    column=col_str,
                    description=f"Column '{col_str}' has {len(all_issues)} potential spelling inconsistency group(s)",
                    details={"column": col_str, "issues": all_issues[:10]},
                ))

        if not findings:
            findings.append(Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="No inconsistent spelling detected in categorical columns",
                details={},
            ))

        return findings
