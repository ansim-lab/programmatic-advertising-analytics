"""Reusable interactive dashboard sidebar filters."""

import streamlit as st

from data_access import load_manifest, create_connection, reporting_fingerprint
from labels import format_dimension_label
from filters import (
    SHARED_FILTERS,
    IMPRESSION_FILTERS,
    FILTER_GROUPS,
    DAYPARTS,
    DAYS_OF_WEEK
)


@st.cache_data(show_spinner=False)
def load_filter_options(datamart_fingerprint):
    """Retrieve available filter values from reporting tables."""

    manifest = load_manifest()
    connection = create_connection(manifest)

    try:
        options = {}

        # Date range across both reporting populations

        date_bounds = connection.execute("""
            SELECT MIN(min_date), MAX(max_date)
            FROM (
                SELECT MIN(date) AS min_date, MAX(date) AS max_date
                FROM agg_bidding_hourly
                UNION ALL
                SELECT MIN(date), MAX(date)
                FROM agg_impression_hourly
            )
        """).fetchone()

        options["date_range"] = date_bounds

        # Shared filter options

        for attribute in SHARED_FILTERS:

            if attribute in {"daypart", "day_of_week"}:
                continue

            rows = connection.execute(f"""
                SELECT DISTINCT "{attribute}" AS value
                FROM agg_bidding_hourly
                WHERE "{attribute}" IS NOT NULL
                UNION
                SELECT DISTINCT "{attribute}" AS value
                FROM agg_impression_hourly
                WHERE "{attribute}" IS NOT NULL
                ORDER BY value
            """).fetchall()

            options[attribute] = [row[0] for row in rows]

        # Derived temporal filters

        options["daypart"] = DAYPARTS.copy()
        options["day_of_week"] = DAYS_OF_WEEK.copy()

        # Impression-only filter options

        for attribute in IMPRESSION_FILTERS:

            rows = connection.execute(f"""
                SELECT DISTINCT "{attribute}"
                FROM agg_impression_hourly
                WHERE "{attribute}" IS NOT NULL
                ORDER BY "{attribute}"
            """).fetchall()

            options[attribute] = [row[0] for row in rows]

        # Observed audience segments

        audience_rows = connection.execute("""
            SELECT
                tag_id,
                audience_category,
                audience_segment
            FROM reporting_audience_tag
            WHERE is_observed
            ORDER BY audience_category, audience_segment
        """).fetchall()

        options["audience_tags"] = {
            row[0]: f"{row[1]} — {row[2]} ({row[0]})"
            for row in audience_rows
        }

        return options

    finally:
        connection.close()


def default_filters(options):
    """Return unrestricted dashboard filter selections."""

    return {
        "date_range": tuple(options["date_range"]),
        **{attribute: [] for attribute in SHARED_FILTERS},
        **{attribute: [] for attribute in IMPRESSION_FILTERS},
        "audience_tags": []
    }


def reset_filters(options, key_prefix):
    """Reset applied filters and associated widget states."""

    defaults = default_filters(options)

    st.session_state[f"{key_prefix}_applied_filters"] = defaults

    for attribute, value in defaults.items():
        st.session_state[f"{key_prefix}_{attribute}"] = value


def render_sidebar_filters(
    options,
    allow_impression_filters=True,
    key_prefix="shared"
):
    """Render grouped filters and return applied selections."""

    state_key = f"{key_prefix}_applied_filters"

    if state_key not in st.session_state:
        st.session_state[state_key] = default_filters(options)

    applied_filters = st.session_state[state_key]

    with st.sidebar:

        st.header("Dashboard Filters")

        st.button(
            "Reset All Filters",
            on_click=reset_filters,
            args=(options, key_prefix),
            key=f"{key_prefix}_reset",
            use_container_width=True
        )

        with st.form(
            key=f"{key_prefix}_filter_form",
            border=False
        ):

            selections = {}

            selections["date_range"] = st.date_input(
                "Date Range",
                value=applied_filters["date_range"],
                min_value=options["date_range"][0],
                max_value=options["date_range"][1],
                key=f"{key_prefix}_date_range"
            )

            selections["advertiser"] = st.multiselect(
                "Advertiser",
                options=options["advertiser"],
                format_func=lambda value: format_dimension_label("advertiser", value),
                default=applied_filters["advertiser"],
                placeholder="All advertisers",
                key=f"{key_prefix}_advertiser"
            )

            for group, attributes in FILTER_GROUPS.items():

                group_attributes = [
                    attribute for attribute in attributes
                    if attribute not in {"date_range", "advertiser"}
                ]

                if not group_attributes:
                    continue

                impression_only = group in {
                    "Landing Page", "Audience"
                }

                if impression_only and not allow_impression_filters:
                    continue

                with st.expander(group, expanded=False):

                    for attribute in group_attributes:

                        if attribute == "audience_tags":

                            selections[attribute] = st.multiselect(
                                "Audience Segments",
                                options=list(options[attribute]),
                                default=applied_filters[attribute],
                                format_func=lambda tag: (
                                    options["audience_tags"][tag]
                                ),
                                placeholder="All audience segments",
                                key=f"{key_prefix}_{attribute}"
                            )

                        else:

                            label = SHARED_FILTERS.get(
                                attribute,
                                IMPRESSION_FILTERS.get(attribute)
                            )

                            selections[attribute] = st.multiselect(
                                label,
                                options=options[attribute],
                                format_func=lambda value, attribute= \
                                    attribute: format_dimension_label(attribute, value),
                                default=applied_filters[attribute],
                                placeholder="All",
                                key=f"{key_prefix}_{attribute}"
                            )

            submitted = st.form_submit_button(
                "Apply Filters",
                type="primary",
                use_container_width=True
            )

        if submitted:

            if len(selections["date_range"]) != 2:

                st.warning("Please select both start and end dates.")

            else:

                st.session_state[state_key] = {
                    **default_filters(options),
                    **selections
                }

        st.caption("Empty selections include all available values.")

    result = st.session_state[state_key].copy()

    if not allow_impression_filters:
        for attribute in [*IMPRESSION_FILTERS, "audience_tags"]:
            result[attribute] = []

    return result
