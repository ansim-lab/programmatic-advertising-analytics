"""Display-only formatting for dashboard dimension labels."""

import re


def format_dimension_label(attribute, value):
    """Remove redundant internal identifiers from display labels."""

    if not isinstance(value, str):
        return str(value)

    if attribute in {"advertiser", "exchange"}:
        return re.sub(
            r"(\s*\(\d+\))$",
            "",
            value
        ) if re.search(
            r"\(\d+\)\s*\(\d+\)$",
            value
        ) else value

    if attribute == "landing_page":
        return re.sub(r"\s*\(\d+\)$", "", value)

    return value
