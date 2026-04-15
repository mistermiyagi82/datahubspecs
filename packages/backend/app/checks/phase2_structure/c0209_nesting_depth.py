from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity


def _json_depth(obj: object, current: int = 1) -> int:
    """Recursively compute the maximum nesting depth of a JSON structure."""
    if isinstance(obj, dict):
        if not obj:
            return current
        return max(_json_depth(v, current + 1) for v in obj.values())
    elif isinstance(obj, list):
        if not obj:
            return current
        return max(_json_depth(item, current + 1) for item in obj)
    else:
        return current


def _xml_depth(element: object, current: int = 1) -> int:
    """Recursively compute the maximum nesting depth of an XML tree."""
    children = list(element)  # type: ignore[call-overload]
    if not children:
        return current
    return max(_xml_depth(child, current + 1) for child in children)


class NestingDepthCheck(BaseCheck):
    check_id = "2.9"
    name = "Nestingdiepte"
    phase = 2
    description = "Check JSON/XML nesting depth"
    formats = [FileFormat.JSON, FileFormat.XML]

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        max_depth = 0

        if ctx.format == FileFormat.JSON and ctx.raw_json is not None:
            max_depth = _json_depth(ctx.raw_json)
        elif ctx.format == FileFormat.XML and ctx.raw_xml_tree is not None:
            root = ctx.raw_xml_tree
            # lxml tree: get root element if it's an ElementTree
            if hasattr(root, "getroot"):
                root = root.getroot()
            max_depth = _xml_depth(root)

        threshold = config.max_nesting_depth

        if max_depth > threshold:
            return [Finding(
                severity=Severity.WARNING,
                check_id=self.check_id,
                description=(
                    f"Nesting depth is {max_depth}, exceeds maximum of {threshold}"
                ),
                details={"max_depth": max_depth, "threshold": threshold},
            )]
        else:
            return [Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description=f"Nesting depth is {max_depth} (threshold: {threshold})",
                details={"max_depth": max_depth, "threshold": threshold},
            )]
