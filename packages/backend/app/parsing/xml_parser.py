from collections import Counter

import pandas as pd
from lxml import etree

from app.models.file_context import FileContext


def parse_xml(ctx: FileContext) -> None:
    """Parse an XML file into *ctx* (in-place).

    - Parses with lxml and stores the tree in ``ctx.raw_xml_tree``.
    - Detects the most common child tag of the root element (the
      "repeating element").
    - Converts those repeating elements into ``ctx.dataframe`` by
      extracting each element's child-tag text into a dict.
    """
    tree = etree.parse(str(ctx.file_path))  # noqa: S320
    ctx.raw_xml_tree = tree

    root = tree.getroot()
    if len(root) == 0:
        return

    # Find the repeating element tag (most common direct child tag)
    tag_counts: Counter[str] = Counter()
    for child in root:
        # Strip namespace if present
        tag = etree.QName(child.tag).localname if "}" in child.tag else child.tag
        tag_counts[tag] += 1

    repeating_tag = tag_counts.most_common(1)[0][0]

    # Convert repeating elements to list of dicts
    records: list[dict[str, str]] = []
    for child in root:
        tag = etree.QName(child.tag).localname if "}" in child.tag else child.tag
        if tag != repeating_tag:
            continue
        record: dict[str, str] = {}
        for field in child:
            field_tag = (
                etree.QName(field.tag).localname
                if "}" in field.tag
                else field.tag
            )
            record[field_tag] = field.text or ""
        records.append(record)

    if records:
        ctx.dataframe = pd.DataFrame(records)
