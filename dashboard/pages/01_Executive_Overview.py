"""Executive Overview dashboard page."""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from data_access import load_manifest, create_connection, timed_query, reporting_fingerprint
from labels import format_dimension_label
from styling import render_page_header, render_kpi_group, style_chart, render_chart
from metrics import safe_divide
from filters import build_filter_clause, active_impression_filters
from metrics import (
    calculate_bidding_kpis,
    calculate_impression_kpis,
    format_number,
    format_percentage,
    format_currency
)
from sidebar import load_filter_options, render_sidebar_filters




def calculate_bid_cpm_comparison(bidding, monetary_conventions):
    """Calculate submitted and winning bid CPM using bidding measures."""

    cpm_divisor = (
        monetary_conventions["source_price_to_usd_divisor"]
        / monetary_conventions["impressions_per_cpm"]
    )

    submitted_bid_cpm = safe_divide(
        bidding["bid_price_sum"],
        bidding["bid_count"] * cpm_divisor
    )

    winning_bid_cpm = safe_divide(
        bidding["won_bid_price_sum"],
        bidding["won_bid_count"] * cpm_divisor
    )

    cpm_ratio = safe_divide(winning_bid_cpm, submitted_bid_cpm)

    return {
        "submitted_bid_cpm": submitted_bid_cpm,
        "winning_bid_cpm": winning_bid_cpm,
        "winning_bid_cpm_difference": (
            cpm_ratio - 1 if cpm_ratio is not None else None
        )
    }


@st.cache_data(show_spinner=False)
def load_executive_overview(filters, datamart_fingerprint):
    """Retrieve filtered reporting measures and query timings."""

    manifest = load_manifest()
    connection = create_connection(manifest)

    try:

        bidding_where, bidding_parameters = build_filter_clause(
            filters, "bidding"
        )

        impression_where, impression_parameters = build_filter_clause(
            filters, "impression"
        )

        bidding_sql = f"""
            SELECT
                SUM(bid_count) AS bid_count,
            SUM(won_bid_count) AS won_bid_count,
            SUM(bid_price::BIGINT * bid_count) AS bid_price_sum,
            SUM(floor_price::BIGINT * bid_count) AS floor_price_sum,
            SUM(bid_price::BIGINT * won_bid_count) AS won_bid_price_sum,
            SUM(floor_price::BIGINT * won_bid_count) AS won_floor_price_sum
            FROM agg_bidding_hourly AS f
            {bidding_where}
        """

        impression_sql = f"""
            SELECT
                SUM(impression_count) AS impression_count,
            SUM(click_count) AS click_count,
            SUM(clicked_impressions) AS clicked_impressions,
            SUM(converted_impressions) AS converted_impressions,
            SUM(bid_price::BIGINT * impression_count) AS bid_price_sum,
            SUM(floor_price::BIGINT * impression_count) AS floor_price_sum,
            SUM(paying_price::BIGINT * impression_count) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0) AS paying_price_sum,
            SUM(bid_price::BIGINT * impression_count) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0) AS cost_eligible_bid_price_sum,
            COALESCE(SUM(impression_count) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0), 0) AS cost_eligible_impressions,
            COALESCE(SUM(click_count) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0), 0) AS cost_eligible_clicks,
            COALESCE(SUM(clicked_impressions) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0), 0) AS cost_eligible_clicked_impressions,
            COALESCE(SUM(converted_impressions) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0), 0) AS cost_eligible_converted_impressions,
            SUM(impressions_with_user_id) AS impressions_with_user_id,
            COALESCE(SUM(impression_count) FILTER (WHERE paying_price IS NULL), 0) AS missing_paying_price_count,
            SUM(reconstructed_impressions) AS reconstructed_impressions
            FROM agg_impression_hourly AS f
            {impression_where}
        """

        bidding, bidding_time = timed_query(
            connection,
            bidding_sql,
            bidding_parameters
        )

        impressions, impression_time = timed_query(
            connection,
            impression_sql,
            impression_parameters
        )

        bidding_measures = bidding.iloc[0].to_dict()
        impression_measures = impressions.iloc[0].to_dict()

        # Normalize empty additive populations to zero.
        # Preserve undefined paying price sums.

        import pandas as pd

        bidding_measures = {
            name: 0 if pd.isna(value) else value
            for name, value in bidding_measures.items()
        }

        impression_measures = {
            name: (
                None if name == "paying_price_sum" else 0
            ) if pd.isna(value) else value
            for name, value in impression_measures.items()
        }

        return (
            manifest,
            bidding_measures,
            impression_measures,
            bidding_time,
            impression_time
        )

    finally:
        connection.close()



@st.cache_data(show_spinner=False)
def load_performance_trends(filters, datamart_fingerprint):
    import pandas as pd

    manifest = load_manifest()
    connection = create_connection(manifest)
    frames = []
    try:
        for population, table, expressions in [
            ("bidding", "agg_bidding_hourly", """SUM(bid_count) AS bid_count,
            SUM(won_bid_count) AS won_bid_count,
            SUM(bid_price::BIGINT * bid_count) AS bid_price_sum,
            SUM(floor_price::BIGINT * bid_count) AS floor_price_sum,
            SUM(bid_price::BIGINT * won_bid_count) AS won_bid_price_sum,
            SUM(floor_price::BIGINT * won_bid_count) AS won_floor_price_sum"""),
            ("impression", "agg_impression_hourly", """SUM(impression_count) AS impression_count,
            SUM(click_count) AS click_count,
            SUM(clicked_impressions) AS clicked_impressions,
            SUM(converted_impressions) AS converted_impressions,
            SUM(bid_price::BIGINT * impression_count) AS bid_price_sum,
            SUM(floor_price::BIGINT * impression_count) AS floor_price_sum,
            SUM(paying_price::BIGINT * impression_count) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0) AS paying_price_sum,
            SUM(bid_price::BIGINT * impression_count) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0) AS cost_eligible_bid_price_sum,
            COALESCE(SUM(impression_count) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0), 0) AS cost_eligible_impressions,
            COALESCE(SUM(click_count) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0), 0) AS cost_eligible_clicks,
            COALESCE(SUM(clicked_impressions) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0), 0) AS cost_eligible_clicked_impressions,
            COALESCE(SUM(converted_impressions) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0), 0) AS cost_eligible_converted_impressions,
            SUM(impressions_with_user_id) AS impressions_with_user_id,
            COALESCE(SUM(impression_count) FILTER (WHERE paying_price IS NULL), 0) AS missing_paying_price_count,
            SUM(reconstructed_impressions) AS reconstructed_impressions""")
        ]:
            where, parameters = build_filter_clause(filters, population)
            sql = f"""
                SELECT f.date, f.hour, {expressions}
                FROM {table} AS f
                {where}
                GROUP BY f.date, f.hour
                ORDER BY f.date, f.hour
            """
            frame, elapsed = timed_query(connection, sql, parameters)
            frame["Timestamp"] = pd.to_datetime(frame.pop("date")) + pd.to_timedelta(frame.pop( \
                "hour"), unit="h")
            frames.append(frame.set_index("Timestamp"))
    finally:
        connection.close()

    def normalize_measures(row):
        return {
            key: (None if key == "paying_price_sum" else 0) if pd.isna(value) else value
            for key, value in row.items()
        }

    def calculate_metrics(bidding, impressions):
        monetary = manifest["monetary_conventions"]
        bidding_kpis = calculate_bidding_kpis(bidding)
        impression_kpis = calculate_impression_kpis(impressions, monetary)
        comparison = calculate_bid_cpm_comparison(bidding, monetary)
        return {
            "Total Bids": bidding["bid_count"],
            "Winning Bids": bidding["won_bid_count"],
            "Submitted Bid CPM": comparison["submitted_bid_cpm"],
            "Clicked Impressions": impressions["clicked_impressions"],
            "Impressions": impressions["impression_count"],
            "Win Rate": bidding_kpis["win_rate"],
            "Media Cost": impression_kpis["media_cost"],
            "Clicks": impressions["click_count"],
            "CTR": impression_kpis["ctr"],
            "Conversions": impressions["converted_impressions"],
            "CVR": impression_kpis["cvr"],
            "CPM": impression_kpis["cpm"],
            "CPC": impression_kpis["cpc"],
            "CPA": impression_kpis["cpa"],
            "Winning Bid CPM": comparison["winning_bid_cpm"]
        }

    start, end = filters["date_range"]
    timestamps = pd.date_range(start, pd.Timestamp(end) + pd.Timedelta(hours=23), freq="h")
    daily_frames = [frame.groupby(frame.index.normalize()).sum(min_count=1) for frame in frames]
    hourly_rows = []
    daily_rows = []
    for timestamp in timestamps:
        measures = [normalize_measures(frame.reindex([timestamp]).iloc[0]) for frame in frames]
        metrics = calculate_metrics(*measures)
        # Keep absent population observations as gaps, not invented zeros.
        for population_index, labels in enumerate([
            ["Total Bids", "Win Rate", "Winning Bid CPM", "Winning Bids", "Submitted Bid CPM"],
            ["Impressions", "Clicked Impressions", "Media Cost", "Clicks", "CTR", "Conversions", \
                "CVR", "CPM", "CPC", "CPA"]
        ]):
            if timestamp not in frames[population_index].index:
                for label in labels:
                    metrics[label] = None
        hourly_rows.append({"Timestamp": timestamp, **metrics})
        if timestamp.hour == 0:
            measures = [normalize_measures(frame.reindex([timestamp]).iloc[0]) for frame in daily_frames]
            daily_rows.append({"Date": timestamp, **calculate_metrics(*measures)})
    return pd.DataFrame(hourly_rows), pd.DataFrame(daily_rows)


@st.cache_data(show_spinner=False)
def load_advertiser_comparison(filters, datamart_fingerprint):
    manifest = load_manifest()
    monetary = manifest["monetary_conventions"]
    connection = create_connection(manifest)
    populations = []
    try:
        for population, table, expressions in [
            ("bidding", "agg_bidding_hourly", """SUM(bid_count) AS bid_count,
            SUM(won_bid_count) AS won_bid_count,
            SUM(bid_price::BIGINT * bid_count) AS bid_price_sum,
            SUM(floor_price::BIGINT * bid_count) AS floor_price_sum,
            SUM(bid_price::BIGINT * won_bid_count) AS won_bid_price_sum,
            SUM(floor_price::BIGINT * won_bid_count) AS won_floor_price_sum"""),
            ("impression", "agg_impression_hourly", """SUM(impression_count) AS impression_count,
            SUM(click_count) AS click_count,
            SUM(clicked_impressions) AS clicked_impressions,
            SUM(converted_impressions) AS converted_impressions,
            SUM(bid_price::BIGINT * impression_count) AS bid_price_sum,
            SUM(floor_price::BIGINT * impression_count) AS floor_price_sum,
            SUM(paying_price::BIGINT * impression_count) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0) AS paying_price_sum,
            SUM(bid_price::BIGINT * impression_count) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0) AS cost_eligible_bid_price_sum,
            COALESCE(SUM(impression_count) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0), 0) AS cost_eligible_impressions,
            COALESCE(SUM(click_count) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0), 0) AS cost_eligible_clicks,
            COALESCE(SUM(clicked_impressions) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0), 0) AS cost_eligible_clicked_impressions,
            COALESCE(SUM(converted_impressions) FILTER (WHERE paying_price IS NOT NULL AND paying_price >= 0), 0) AS cost_eligible_converted_impressions,
            SUM(impressions_with_user_id) AS impressions_with_user_id,
            COALESCE(SUM(impression_count) FILTER (WHERE paying_price IS NULL), 0) AS missing_paying_price_count,
            SUM(reconstructed_impressions) AS reconstructed_impressions""")
        ]:
            where, parameters = build_filter_clause(filters, population)
            frame, _ = timed_query(connection, f"""
                SELECT f.advertiser, {expressions}
                FROM {table} AS f
                {where}
                GROUP BY f.advertiser
            """, parameters)
            populations.append(frame.set_index("advertiser"))
    finally:
        connection.close()
    rows = []
    for advertiser in populations[0].index.union(populations[1].index):
        bidding, impressions = [
            {key: (None if key == "paying_price_sum" else 0) if pd.isna(value) else value
             for key, value in frame.reindex([advertiser]).iloc[0].items()}
            for frame in populations
        ]
        bk = calculate_bidding_kpis(bidding)
        ik = calculate_impression_kpis(impressions, monetary)
        prices = calculate_bid_cpm_comparison(bidding, monetary)
        gap = safe_divide(
            impressions["cost_eligible_bid_price_sum"] - impressions["paying_price_sum"]
            if impressions["paying_price_sum"] is not None else None,
            impressions["cost_eligible_impressions"] * monetary["source_price_to_usd_divisor"] / \
                monetary["impressions_per_cpm"]
        )
        rows.append({
            "Advertiser": advertiser,
            "Total Bids": bidding["bid_count"],
            "Winning Bids": bidding["won_bid_count"],
            "Total Impressions": impressions["impression_count"],
            "Win Rate": bk["win_rate"],
            "Clicks": impressions["click_count"],
            "Clicked Impressions": impressions["clicked_impressions"],
            "CTR": ik["ctr"],
            "Conversions": impressions["converted_impressions"],
            "CVR": ik["cvr"],
            "Total Media Cost": ik["media_cost"],
            "CPC": ik["cpc"],
            "CPA": ik["cpa"],
            "Avg. Submitted Bid CPM": prices["submitted_bid_cpm"],
            "Avg. Winning Bid CPM": prices["winning_bid_cpm"],
            "Media CPM": ik["cpm"],
            "Bid-to-Media CPM Gap": gap
        })
    return pd.DataFrame(rows)


@st.cache_data(show_spinner=False)
def load_overview_reach(advertiser, datamart_fingerprint):
    connection = create_connection(load_manifest())
    try:
        reach, _ = timed_query(connection, "SELECT * FROM report_reach WHERE advertiser = ?", [advertiser])
        frequency, _ = timed_query(connection, \
            ('SELECT frequency, user_count, impression_count FROM ' 
                'report_frequency WHERE advertiser = ? ORDER BY frequency'), [advertiser])
        exposure_where = "" if advertiser == "All" else "WHERE advertiser = ?"
        exposure_parameters = [] if advertiser == "All" else [advertiser]
        exposure, _ = timed_query(connection, f"""
            SELECT LEAST(exposure_number, 11) AS exposure_number,
                SUM(impression_count) AS impressions,
                SUM(click_count) AS clicks,
                SUM(clicked_impressions) AS clicked,
                SUM(converted_impressions) AS converted,
                SUM(paying_price_sum) AS paying,
                SUM(cost_eligible_clicks) AS eligible_clicks,
                SUM(cost_eligible_converted_impressions) AS eligible_converted
            FROM report_exposure
            {exposure_where}
            GROUP BY 1 ORDER BY 1
        """, exposure_parameters)
    finally:
        connection.close()
    return reach, frequency, exposure

# Dashboard title




# Initialize reporting data and filter controls

try:

    with st.spinner("Initializing dashboard filters..."):
        datamart_fingerprint = reporting_fingerprint()
        filter_options = load_filter_options(datamart_fingerprint)

    applied_filters = render_sidebar_filters(filter_options)

    with st.spinner("Loading reporting data..."):

        (
            manifest,
            bidding,
            impressions,
            bidding_time,
            impression_time
        ) = load_executive_overview(applied_filters, datamart_fingerprint)

except Exception as error:

    st.error(f"Unable to initialize dashboard: {error}")
    st.stop()


# Calculate dashboard KPIs

bidding_kpis = calculate_bidding_kpis(bidding)

impression_kpis = calculate_impression_kpis(
    impressions,
    manifest["monetary_conventions"]
)


# Executive Overview



start_date, end_date = applied_filters["date_range"]

selected_advertisers = applied_filters.get("advertiser", [])

advertiser_caption = (
    ", ".join(format_dimension_label("advertiser", value) for value in selected_advertisers)
    if selected_advertisers else "All advertisers"
)

render_page_header(
    "Executive Overview",
    f"{start_date:%b %d, %Y} – {end_date:%b %d, %Y}"
    f" | {advertiser_caption}"
)

impression_only_filters = active_impression_filters(
    applied_filters
)

if impression_only_filters:

    st.info(
        "Landing page and audience filters apply only to impression "
        "metrics. Total Bids, Win Rate and Winning Bid CPM use shared filters only."
    )

if impressions["impression_count"] == 0:

    st.warning(
        "No impressions match the selected filters."
    )

if bidding["bid_count"] == 0:

    st.warning(
        "No bids match the selected shared filters."
    )


# KPI cards

bid_cpm_comparison = calculate_bid_cpm_comparison(
    bidding,
    manifest["monetary_conventions"]
)

submitted_bid_cpm = bid_cpm_comparison["submitted_bid_cpm"]
winning_bid_cpm = bid_cpm_comparison["winning_bid_cpm"]
winning_bid_cpm_difference = bid_cpm_comparison["winning_bid_cpm_difference"]

winning_bid_cpm_delta = (
    f"{winning_bid_cpm_difference:+.2%} vs. submitted"
    if winning_bid_cpm_difference is not None
    else None
)

bid_media_gap = safe_divide(
    impressions["cost_eligible_bid_price_sum"] - impressions["paying_price_sum"]
    if impressions["paying_price_sum"] is not None else None,
    impressions["cost_eligible_impressions"]
    * manifest["monetary_conventions"]["source_price_to_usd_divisor"]
    / manifest["monetary_conventions"]["impressions_per_cpm"]
)

executive_kpis = [
    {
        "label": 'Total Bids',
        "value": format_number(bidding["bid_count"]),
        "help": 'Total bidding events; shared filters only.'
    },
    {
        "label": 'Total Impressions',
        "value": format_number(impressions["impression_count"]),
        "help": 'Total impressions.'
    },
    {
        "label": 'Win Rate',
        "value": format_percentage(bidding_kpis["win_rate"]),
        "help": 'Winning bids divided by total bids; shared filters only.'
    },
    {
        "label": 'Clicks',
        "value": format_number(impressions["click_count"]),
        "help": 'Recorded click events.'
    },
    {
        "label": 'Clicked Impressions',
        "value": format_number(impressions["clicked_impressions"]),
        "help": 'Impressions with at least one click.'
    },
    {
        "label": 'CTR',
        "value": format_percentage(impression_kpis["ctr"], decimals=4),
        "help": 'Recorded clicks divided by impressions.'
    },
    {
        "label": 'Conversions',
        "value": format_number(impressions["converted_impressions"]),
        "help": 'Impressions associated with at least one conversion.'
    },
    {
        "label": 'CVR',
        "value": format_percentage(impression_kpis["cvr"]),
        "help": 'Converted impressions divided by clicked impressions.'
    },
    {
        "label": 'Total Media Cost',
        "value": format_currency(impression_kpis["media_cost"], decimals=0),
        "help": 'Total eligible media cost in USD, rounded for display.'
    },
    {
        "label": 'CPC',
        "value": format_currency(impression_kpis["cpc"], decimals=4),
        "help": 'Media cost per eligible recorded click.'
    },
    {
        "label": 'CPA',
        "value": format_currency(impression_kpis["cpa"], decimals=4),
        "help": 'Media cost per eligible converted impression.'
    },
    {
        "label": 'Avg. Submitted Bid CPM',
        "value": format_currency(submitted_bid_cpm, decimals=4),
        "help": 'Average submitted bid price; shared filters only.'
    },
    {
        "label": 'Avg. Winning Bid CPM',
        "value": format_currency(winning_bid_cpm, decimals=4),
        "help": 'Average bid price across winning bids; shared filters only.'
    },
    {
        "label": 'Media CPM',
        "value": format_currency(impression_kpis["cpm"], decimals=4),
        "help": 'Media cost per 1,000 cost-eligible impressions.'
    },
    {
        "label": 'Bid-to-Media CPM Gap',
        "value": format_currency(bid_media_gap, decimals=4),
        "help": 'Average bid minus paying price on the same cost-eligible impressions; not savings.'
    },
]

# Group related measures; rates remain visible as supporting card text.
cards = {card["label"]: card for card in executive_kpis}

def panel_card(label, rate=None, description=None):
    card = dict(cards[label])
    if rate:
        rate_names = {"CTR": "CTR (Click-Through Rate)", "CVR": "CVR (Conversion Rate)"}
        rate_name = rate_names.get(rate, rate)
        card["annotation"] = f"{rate_name}: {cards[rate]['value']}"
        card["help"] += " " + cards[rate]["help"]
    elif description:
        card["annotation"] = description
    return card

delivery_column, engagement_column = st.columns([2, 3], gap="small")
with delivery_column:
    render_kpi_group([
        panel_card("Total Bids", description="Submitted auction bids"),
        panel_card("Total Impressions", "Win Rate")
    ], "delivery", columns=2)
with engagement_column:
    render_kpi_group([
        panel_card("Clicks", "CTR"),
        panel_card("Clicked Impressions", description="Impressions with at least one click"),
        panel_card("Conversions", "CVR")
    ], "engagement", columns=3)
# Match the horizontal panel gap with a vertical gap between rows.
st.markdown('<div style="height:1rem" aria-hidden="true"></div>', unsafe_allow_html=True)
media_column, pricing_column = st.columns([2, 3], gap="small")
with media_column:
    render_kpi_group([
        panel_card("Total Media Cost", description="USD media investment"),
        panel_card("CPC", description="Cost per Click"),
        panel_card("CPA", description="Cost per Acquisition")
    ], "media", columns=3)
with pricing_column:
    render_kpi_group(executive_kpis[11:], "efficiency", columns=4)

# Performance trends

st.subheader("Performance Trends")
chart_options = {
    "Bids & Wins": ["Total Bids", "Winning Bids"],
    "Win Rate": ["Win Rate"],
    "Media Cost & Impressions": ["Media Cost", "Impressions"],
    "Clicks, Clicked Impressions & Conversions": ["Clicks", "Clicked Impressions", "Conversions"],
    "CTR & CVR": ["CTR", "CVR"],
    "CPC & CPA": ["CPC", "CPA"],
    "CPM Comparison": ["Submitted Bid CPM", "Winning Bid CPM", "CPM"]
}
series_labels = {
    "Total Bids": "Submitted Bids",
    "Submitted Bid CPM": "Avg. Submitted Bid CPM",
    "Winning Bid CPM": "Avg. Winning Bid CPM",
    "CPM": "Media CPM"
}
legend_column, metric_column = st.columns([5, 3], vertical_alignment="center")
metric = metric_column.selectbox(
    "Performance metric", list(chart_options),
    label_visibility="collapsed", key="performance_trends_metric"
)
selected_series = chart_options[metric]
with st.spinner("Loading performance trends..."):
    hourly, daily = load_performance_trends(applied_filters, datamart_fingerprint)

palette = [("#818CF8", "#4338CA"), ("#2CB5A5", "#0F766E"), ("#A78BFA", "#6D28D9")]
secondary_series = {"Media Cost & Impressions": "Impressions", \
    "Clicks, Clicked Impressions & Conversions": "Conversions", "CTR & CVR": "CVR", \
        "CPC & CPA": "CPA"}.get(metric)

def series_format(series):
    if series == "CTR":
        return ".4%", ""
    if series in ("CVR", "Win Rate"):
        return ".2%", ""
    if series == "Media Cost":
        return ",.2f", "$"
    if series in ("CPM", "CPC", "CPA", "Submitted Bid CPM", "Winning Bid CPM"):
        return ".4f", "$"
    return ",.0f", ""

legend_items = []
for index, series in enumerate(selected_series):
    label = series_labels.get(series, series)
    color = palette[index][1]
    legend_items.append(f'<span style="white-space:nowrap;margin-right:18px;color:{color}">● {label}</span>')
legend_column.markdown(" ".join(legend_items), unsafe_allow_html=True)

fig = go.Figure()
plot_data = hourly
x_column = "Timestamp"
hover_date = "%b %d, %H:%M"
for index, series in enumerate(selected_series):
    if plot_data[series].isna().all():
        continue
    color, dark_color = palette[index]
    trace_color = color
    number_format, currency_prefix = series_format(series)
    fig.add_trace(go.Scatter(
        name=series_labels.get(series, series),
        x=plot_data[x_column],
        y=plot_data[series],
        yaxis="y2" if series == secondary_series else "y",
        mode="markers" if series == "CPA" else "lines+markers",
        connectgaps=False,
        line=dict(color=trace_color, width=1.5),
        marker=dict(size=5, color=trace_color, opacity=0.9),
        hovertemplate=(
            "%{fullData.name}<br>%{x|" + hover_date + "}<br>" + "Hourly: "
            + currency_prefix + "%{y:" + number_format + "}<extra></extra>"
        )
    ))

if not fig.data:
    st.info("This metric is unavailable for the selected filters.")
else:
    primary_format, primary_prefix = series_format(selected_series[0])
    primary_title = "USD CPM" if metric == "CPM Comparison" else series_labels.get(selected_series[ \
        0], selected_series[0])
    layout_options = {}
    if secondary_series:
        secondary_format, secondary_prefix = series_format(secondary_series)
        layout_options["yaxis2"] = dict(
            title=secondary_series, overlaying="y", side="right",
            tickformat=",.2f" if secondary_prefix == "$" else secondary_format, tickprefix=secondary_prefix,
            showgrid=False, rangemode="tozero"
        )
    style_chart(
        fig, y_title=primary_title, height=340,
        y_tickformat=",.2f" if primary_prefix == "$" else primary_format,
        x_options=dict(tickformat="%b %d", dtick=86400000, tick0=daily["Date"].iloc[0]),
        y_options=dict(tickprefix=primary_prefix), layout_options=layout_options
    )
    for date in daily["Date"]:
        fig.add_vline(x=date, line_width=1, line_dash="dash", line_color="#CBD5E1")
    render_chart(fig, key="performance_trends_chart")
    st.caption("Hourly values · Actual aggregates for the selected filters. Undefined ratios are omitted.")
    if metric == "Bids & Wins":
        st.caption(('Winning bids use bidding timestamps; impression-event counts may ' 
            'differ by hour or filter.'))


# Advertiser performance comparison
st.subheader("Advertiser Performance Comparison")
comparison = load_advertiser_comparison(applied_filters, datamart_fingerprint)
if comparison.empty:
    st.info("No advertiser observations match the selected filters.")
else:
    ranked = comparison.sort_values("Total Bids", ascending=False)
    labels = [format_dimension_label("advertiser", value) for value in ranked["Advertiser"]]
    figure = go.Figure()
    bid_scale = max(1.0, float(ranked["Total Bids"].max()))
    cpm_values = ranked[["Avg. Winning Bid CPM", "Media CPM"]]
    cpm_scale = max(1e-15, float(cpm_values.max().max())) if cpm_values.notna().any().any() else 1.0
    for metric, color, scale, sign, offset, formatter in [
        ("Total Bids", "#4F46E5", bid_scale, -1, -0.17, format_number),
        ("Winning Bids", "#A5B4FC", bid_scale, -1, 0.17, format_number),
        ("Avg. Winning Bid CPM", "#7C3AED", cpm_scale, 1, -0.17, lambda v: format_currency(v, 4)),
        ("Media CPM", "#C4B5FD", cpm_scale, 1, 0.17, lambda v: format_currency(v, 4))
    ]:
        values = ranked[metric]
        text = [formatter(value) for value in values]
        figure.add_trace(go.Bar(
            x=sign * values / scale, y=[i + offset for i in range(len(labels))],
            width=0.29, orientation="h", name=metric, marker_color=color,
            customdata=list(zip(labels, text)),
            hovertemplate="%{customdata[0]}: %{customdata[1]}<extra>%{fullData.name}</extra>",
            text=text, textposition="outside", cliponaxis=False
        ))
    style_chart(
        figure, title="Bidding Volume & Media Pricing", x_title="", y_title="",
        height=max(300, 70 * len(labels) + 100), show_legend=True,
        layout_options=dict(barmode="overlay", margin=dict(l=15, r=30, t=65, b=50)),
        x_options=dict(range=[-1.22, 1.15], showticklabels=False, showgrid=False, zeroline=True),
        y_options=dict(tickmode="array", tickvals=list(range(len(labels))), ticktext=labels, \
            autorange="reversed", showgrid=False)
    )
    render_chart(figure)
    st.caption(('Winning bids are a subset of total bids. Both CPM measures share ' 
        'a scale. Bid counts and CPM use separate scales. Bidding metrics ' 
        'use shared filters only.'))

# Reach and frequency: independently calculated full-period scope
st.subheader("Reach & Frequency")
st.caption(('Full observation period (June 6–12, 2013). Independent advertiser' 
    ' selection; other dashboard filters do not apply.'))
reach_options = ["All"] + sorted(filter_options["advertiser"])
reach_advertiser = st.session_state.get("overview_reach_advertiser", "All")
if reach_advertiser not in reach_options:
    reach_advertiser = "All"
    st.session_state["overview_reach_advertiser"] = "All"
reach_frame, frequency_frame, exposure_frame = load_overview_reach(reach_advertiser, datamart_fingerprint)
if reach_frame.empty:
    st.info("No reach observations for this advertiser.")
    selector_left, selector_right = st.columns(2)
    with selector_left:
        st.selectbox("Reach advertiser", reach_options, format_func= \
            lambda value: "All advertisers" if value == "All" else format_dimension_label( \
                "advertiser", value), key="overview_reach_advertiser")
    with selector_right:
        st.selectbox("Exposure KPI", ["CTR", "CVR", "CPC", "CPA"], key="overview_exposure_kpi")
else:
    reach = reach_frame.iloc[0]
    reach_kpis = [
        {"label": "Total Impressions", "value": format_number(reach["total_impressions"]), \
            "annotation": "All delivered impressions"},
        {"label": "Distinct User IDs", "value": format_number(reach["distinct_user_ids"]), \
            "annotation": "Deduplicated identified audience"},
        {"label": "User ID Coverage", "value": format_percentage(safe_divide(reach[ \
            "identified_impressions"], reach["total_impressions"])), \
                "annotation": "Impressions with User ID"},
        {"label": "Avg. Frequency", "value": format_number(safe_divide(reach[ \
            "identified_impressions"], reach["distinct_user_ids"]), decimals=2), \
                "annotation": "Impressions per User ID"},
        {"label": "Max. Frequency", "value": format_number(frequency_frame["frequency"].max( \
            )) if not frequency_frame.empty else "N/A", "annotation": "Highest impressions per User ID"}
    ]
    render_kpi_group(reach_kpis, "reach", columns=5)
    st.caption(('User IDs are not necessarily unique individuals. All-advertiser ' 
        'reach is deduplicated, not summed across advertisers.'))
    selector_left, selector_right = st.columns(2)
    with selector_left:
        st.selectbox("Reach advertiser", reach_options, format_func= \
            lambda value: "All advertisers" if value == "All" else format_dimension_label( \
                "advertiser", value), key="overview_reach_advertiser")
    with selector_right:
        metric = st.selectbox("Exposure KPI", ["CTR", "CVR", "CPC", "CPA"], key="overview_exposure_kpi")
    if not frequency_frame.empty:
        frequency_column, exposure_column = st.columns(2)
        buckets = frequency_frame.assign(bucket=frequency_frame["frequency"].clip(upper= \
            11)).groupby("bucket", as_index=False)["user_count"].sum()
        with frequency_column:
            figure = go.Figure(go.Bar(x=buckets["bucket"].map(lambda v: "11+" if v == 11 else str( \
                v)), y=buckets["user_count"], marker_color="#0D9488", hovertemplate= \
                    "Frequency %{x}: %{y:,} User IDs<extra></extra>"))
            style_chart(figure, title="Frequency Distribution", x_title="Impressions per User ID", \
                y_title="User IDs", height=320,
                x_options=dict(type="category", categoryorder="array", categoryarray=[str( \
                    i) for i in range(1, 11)] + ["11+"]),
                layout_options=dict(margin=dict(l=70, r=20, t=55, b=60))
            )
            render_chart(figure)
        with exposure_column:
            divisor = load_manifest()["monetary_conventions"]["source_price_to_usd_divisor"]
            values = []
            for row in exposure_frame.itertuples(index=False):
                cost = safe_divide(row.paying, divisor)
                ratios = {"CTR": safe_divide(row.clicks, row.impressions), "CVR": safe_divide( \
                    row.converted, row.clicked), "CPC": safe_divide(cost, row.eligible_clicks), \
                        "CPA": safe_divide(cost, row.eligible_converted)}
                values.append(ratios[metric])
            figure = go.Figure(go.Scatter(x=exposure_frame["exposure_number"].map( \
                lambda v: "11+" if v == 11 else str(v)), y=values, mode="lines+markers", \
                    connectgaps=False, marker_color="#0D9488"))
            style_chart(figure, title="Performance by Exposure Number", x_title="Exposure Number", \
                y_title=metric, height=320, y_tickformat=".2%" if metric in {"CTR", "CVR"} else "$,.2f",
                x_options=dict(type="category", categoryorder="array", categoryarray=[str( \
                    i) for i in range(1, 11)] + ["11+"]),
                layout_options=dict(margin=dict(l=70, r=20, t=55, b=60))
            )
            render_chart(figure)
        st.caption(('Exposure is ranked within advertiser and User ID; All pools ' 
            'advertiser-level exposures. Unknown IDs and reconstructed ' 
            'impressions are excluded.'))

# Measurement coverage

with st.expander("Measurement Coverage & KPI Definitions", expanded=False):

    st.markdown(
        f"""
        **Measurement populations**

        - Impressions with User ID:
          {format_number(impressions["impressions_with_user_id"])} ({format_percentage( \
              impression_kpis["user_id_coverage"])})
        - Cost-eligible impressions:
          {format_number(impressions["cost_eligible_impressions"])} ({format_percentage( \
              impression_kpis["cost_coverage"], decimals=4)})
        - Impressions with missing paying price:
          {format_number(impressions["missing_paying_price_count"])}
        - Reconstructed impressions:
          {format_number(impressions["reconstructed_impressions"])}

        **Interpretation**

        - Bidding metrics use shared filters only.
        - Impression metrics use all applicable filters.
        - CPM (Cost per Mille), CPC (Cost per Click) and CPA (Cost per Acquisition)
          use matched cost-eligible populations.
        - CTR (Click-Through Rate) uses recorded click events; CVR (Conversion Rate) uses clicked impressions.
        - Winning Bid CPM measures submitted bid prices for winning bids,
          not actual media prices paid.
        - Submitted Bid CPM:
          {format_currency(submitted_bid_cpm, decimals=4)}.
        - The Winning Bid CPM comparison reflects differences between
          bidding populations, not realized savings or causal improvement.
        - User IDs do not necessarily represent unique individuals.
        - CVR (Conversion Rate) represents observed association, not causal attribution.
        - Monetary metrics are expressed in USD.
        - N/A indicates an undefined metric, rather than a valid zero.
        """
    )

# Reporting datamart and query performance

with st.sidebar:

    st.divider()

    with st.expander("Reporting Datamart"):

        st.success("Reporting data connected")

        st.write(
            f"Reporting tables: {manifest['inventory']['tables']}"
        )

        st.write(
            f"Reporting records: {manifest['inventory']['records']:,}"
        )

        st.write(
            f"Storage: "
            f"{manifest['inventory']['size_bytes'] / 1024**2:,.2f} MiB"
        )

    with st.expander("Query Performance"):

        st.write(f"Bidding query: {bidding_time:.3f} s")

        st.write(f"Impression query: {impression_time:.3f} s")

        st.write(
            f"Total query time: "
            f"{bidding_time + impression_time:.3f} s"
        )

        st.caption(
            "Query execution time recorded when the selected "
            "filter result was first calculated. Repeated selections "
            "may use cached results."
        )
