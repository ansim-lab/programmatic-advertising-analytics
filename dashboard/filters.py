"""Shared dashboard filter definitions and parameterized SQL filtering."""

# Shared filter definitions

SHARED_FILTERS = {
    "hour": "Hour",
    "daypart": "Daypart",
    "day_of_week": "Day of Week",
    "advertiser": "Advertiser",
    "exchange": "Exchange",
    "creative": "Creative",
    "domain": "Domain",
    "region": "Region",
    "city": "City",
    "slot_size": "Slot Size",
    "slot_shape": "Slot Shape",
    "slot_visibility": "Slot Visibility",
    "slot_format": "Slot Format",
    "device_type": "Device Type",
    "browser_family": "Browser Family",
    "client_type": "Client Type"
}

IMPRESSION_FILTERS = {
    "landing_page": "Landing Page",
    "gender": "Gender",
    "interest_type": "Interest Type"
}

FILTER_GROUPS = {
    "Temporal": [
        "date_range", "hour", "daypart", "day_of_week"
    ],
    "Commercial": [
        "advertiser", "exchange", "creative"
    ],
    "Inventory": [
        "domain", "slot_size", "slot_shape",
        "slot_visibility", "slot_format"
    ],
    "Geographic": [
        "region", "city"
    ],
    "Technology": [
        "device_type", "browser_family", "client_type"
    ],
    "Landing Page": [
        "landing_page"
    ],
    "Audience": [
        "gender", "interest_type", "audience_tags"
    ]
}

DAYPARTS = [
    "Overnight",
    "Morning",
    "Afternoon",
    "Evening"
]

DAYS_OF_WEEK = [
    "Monday", "Tuesday", "Wednesday", "Thursday",
    "Friday", "Saturday", "Sunday"
]


def filter_expression(attribute, alias="f"):
    """Return the SQL expression for a supported filter."""

    if attribute == "daypart":
        return f"""
            CASE
                WHEN {alias}.hour BETWEEN 0 AND 5 THEN 'Overnight'
                WHEN {alias}.hour BETWEEN 6 AND 11 THEN 'Morning'
                WHEN {alias}.hour BETWEEN 12 AND 17 THEN 'Afternoon'
                ELSE 'Evening'
            END
        """

    if attribute == "day_of_week":
        return f"dayname({alias}.date)"

    if attribute in SHARED_FILTERS or attribute in IMPRESSION_FILTERS:
        return f'{alias}."{attribute}"'

    raise ValueError(f"Unsupported filter attribute: {attribute}")


def normalize_selection(selection):
    """Normalize unrestricted and multiple-value selections."""

    if selection is None:
        return []

    if isinstance(selection, (str, int)):
        selection = [selection]
    else:
        selection = list(selection)

    if "All" in selection:
        return []

    return list(dict.fromkeys(selection))


def build_filter_clause(filters, population, alias="f"):
    """Build a parameterized WHERE clause for a reporting population."""

    if population not in {"bidding", "impression"}:
        raise ValueError(f"Unsupported reporting population: {population}")

    supported_filters = {
        "date_range",
        *SHARED_FILTERS,
        *IMPRESSION_FILTERS,
        "audience_tags"
    }

    unknown_filters = set(filters) - supported_filters

    if unknown_filters:
        raise ValueError(f"Unsupported filters: {unknown_filters}")

    conditions = []
    parameters = []

    # Date range

    date_range = filters.get("date_range")

    if date_range is not None:
        if len(date_range) != 2:
            raise ValueError("Date range requires two dates.")

        start_date, end_date = date_range

        if start_date > end_date:
            raise ValueError("Start date cannot follow end date.")

        conditions.append(f"{alias}.date BETWEEN ? AND ?")
        parameters.extend([start_date, end_date])

    # Shared and impression-only attributes

    applicable_filters = dict(SHARED_FILTERS)

    if population == "impression":
        applicable_filters.update(IMPRESSION_FILTERS)

    for attribute in applicable_filters:
        values = normalize_selection(filters.get(attribute))

        if not values:
            continue

        expression = filter_expression(attribute, alias)
        placeholders = ", ".join("?" for _ in values)

        conditions.append(
            f"({expression}) IN ({placeholders})"
        )

        parameters.extend(values)

    # Deduplicated audience segment membership

    if population == "impression":
        audience_tags = normalize_selection(
            filters.get("audience_tags")
        )

        if audience_tags:
            placeholders = ", ".join(
                "?" for _ in audience_tags
            )

            conditions.append(f"""
                EXISTS (
                    SELECT 1
                    FROM reporting_audience_profile_tag AS apt
                    WHERE apt.audience_profile_id = {alias}.audience_profile_id
                    AND apt.tag_id IN ({placeholders})
                )
            """)

            parameters.extend(audience_tags)

    where_clause = (
        "WHERE " + " AND ".join(conditions)
        if conditions else ""
    )

    return where_clause, parameters


def build_advertiser_clause(advertiser, alias="f"):
    """Build the advertiser-only filter for specialized reporting."""

    if advertiser is None or advertiser == "All":
        return "", []

    return f"{alias}.advertiser = ?", [advertiser]


def active_impression_filters(filters):
    """Identify active filters that do not apply to bidding data."""

    return [
        attribute
        for attribute in [*IMPRESSION_FILTERS, "audience_tags"]
        if normalize_selection(filters.get(attribute))
    ]
