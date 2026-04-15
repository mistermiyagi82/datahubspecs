import json

import pandas as pd

from app.checks.base import BaseCheck
from app.models.file_context import FileContext
from app.models.finding import Finding
from app.models.check_config import CheckConfig
from app.models.enums import FileFormat, Severity


class StructuralIntegrityCheck(BaseCheck):
    check_id = "1.6"
    name = "Structurele integriteit"
    phase = 1
    description = "Parse the file and verify it parses without errors"
    formats = None

    def execute(self, ctx: FileContext, config: CheckConfig) -> list[Finding]:
        if ctx.format == FileFormat.UNKNOWN:
            return [
                Finding(
                    severity=Severity.ERROR,
                    check_id=self.check_id,
                    description="Cannot parse file with unknown format",
                )
            ]

        try:
            if ctx.format == FileFormat.CSV:
                self._parse_csv(ctx)
            elif ctx.format == FileFormat.EXCEL:
                self._parse_excel(ctx)
            elif ctx.format == FileFormat.JSON:
                self._parse_json(ctx)
            elif ctx.format == FileFormat.XML:
                self._parse_xml(ctx)
            else:
                return [
                    Finding(
                        severity=Severity.INFO,
                        check_id=self.check_id,
                        description=f"No parser available for format: {ctx.format.value}",
                    )
                ]
        except Exception as e:
            return [
                Finding(
                    severity=Severity.ERROR,
                    check_id=self.check_id,
                    description=f"Failed to parse file: {e}",
                    details={"error_type": type(e).__name__, "error": str(e)},
                )
            ]

        return [
            Finding(
                severity=Severity.INFO,
                check_id=self.check_id,
                description="File parsed successfully",
            )
        ]

    def _parse_csv(self, ctx: FileContext) -> None:
        """Parse CSV file into DataFrame."""
        try:
            from app.parsing.csv_parser import parse_csv

            parse_csv(ctx)  # mutates ctx in-place
        except ImportError:
            ctx.dataframe = pd.read_csv(
                ctx.file_path,
                dtype=str,
                keep_default_na=False,
                sep=ctx.delimiter or ",",
                encoding=ctx.encoding or "utf-8",
            )

    def _parse_excel(self, ctx: FileContext) -> None:
        """Parse Excel file into DataFrame."""
        try:
            from app.parsing.excel_parser import parse_excel

            parse_excel(ctx)  # mutates ctx in-place
        except ImportError:
            ctx.dataframe = pd.read_excel(
                ctx.file_path,
                dtype=str,
                keep_default_na=False,
                engine="openpyxl",
            )

    def _parse_json(self, ctx: FileContext) -> None:
        """Parse JSON file."""
        try:
            from app.parsing.json_parser import parse_json

            parse_json(ctx)  # mutates ctx in-place
        except ImportError:
            encoding = ctx.encoding or "utf-8"
            with open(ctx.file_path, "r", encoding=encoding) as f:
                data = json.load(f)
            ctx.raw_json = data
            if isinstance(data, list):
                ctx.dataframe = pd.json_normalize(data)
            elif isinstance(data, dict):
                # Check for a single key with a list value
                list_keys = [k for k, v in data.items() if isinstance(v, list)]
                if len(list_keys) == 1:
                    ctx.dataframe = pd.json_normalize(data[list_keys[0]])

    def _parse_xml(self, ctx: FileContext) -> None:
        """Parse XML file."""
        try:
            from app.parsing.xml_parser import parse_xml

            parse_xml(ctx)  # mutates ctx in-place
        except ImportError:
            from lxml import etree

            encoding = ctx.encoding or "utf-8"
            tree = etree.parse(str(ctx.file_path))
            ctx.raw_xml_tree = tree
            root = tree.getroot()

            # Try to convert repeating elements to DataFrame
            if len(root) > 0:
                # Find most common child tag
                from collections import Counter

                tags = Counter(child.tag for child in root)
                most_common_tag = tags.most_common(1)[0][0]
                rows = []
                for elem in root.findall(most_common_tag):
                    row = {}
                    for child in elem:
                        row[child.tag] = child.text
                    rows.append(row)
                if rows:
                    ctx.dataframe = pd.DataFrame(rows)
