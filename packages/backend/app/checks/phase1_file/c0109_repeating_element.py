from collections import Counter

from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity


class RepeatingElementCheck(BaseCheck):
    check_id = "1.9"
    name = "Herhalend element"
    phase = 1
    description = "Identify the repeating element in XML files"
    formats = [FileFormat.XML]

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        tree = ctx.raw_xml_tree
        if tree is None:
            return [
                Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    description="No parsed XML tree available (parsing may have failed)",
                )
            ]

        try:
            root = tree.getroot()
        except AttributeError:
            # tree might be the root element itself
            root = tree

        children = list(root)
        if not children:
            return [
                Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    description="XML root element has no children",
                )
            ]

        # Count child tags
        tag_counts = Counter(child.tag for child in children)
        most_common_tag, count = tag_counts.most_common(1)[0]

        # Strip namespace prefix for display
        display_tag = most_common_tag
        if "}" in display_tag:
            display_tag = display_tag.split("}")[-1]

        ctx.metadata["repeating_element"] = most_common_tag

        if count < 2:
            return [
                Finding(
                    severity=Severity.WARNING,
                    check_id=self.check_id,
                    description="No clear repeating element pattern found",
                    details={"tags": dict(tag_counts)},
                )
            ]

        return [
            Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description=f"Repeating element: <{display_tag}> ({count} occurrences)",
                details={
                    "repeating_element": most_common_tag,
                    "count": count,
                    "all_tags": dict(tag_counts),
                },
            )
        ]
