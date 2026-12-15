"""Bidding Efficiency: observed auction performance."""
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from data_access import load_manifest, create_connection, reporting_fingerprint
from filters import build_filter_clause
from sidebar import load_filter_options, render_sidebar_filters
from labels import format_dimension_label
from metrics import format_number, format_percentage, format_currency
from styling import render_page_header, render_kpi_group, style_chart, render_chart
@st.cache_data(show_spinner=False)
def load_bidding_views(filters, fingerprint):
    manifest = load_manifest()
    where, parameters = build_filter_clause(filters, "bidding")
    connection = create_connection(manifest)
    views = {}
    try:
        for name, dimensions in {
            "hourly": "date, hour",
            "exchange": "advertiser, exchange",
            "daypart": "hour",
            "price": "bid_price"
        }.items():
            views[name] = connection.execute(f"""
                SELECT {dimensions},
                    SUM(bid_count) AS bids,
                    SUM(won_bid_count) AS wins,
                    SUM(bid_price * CAST(bid_count AS BIGINT)) AS bid_sum,
                    SUM(bid_price * CAST(won_bid_count AS BIGINT)) AS win_sum
                FROM agg_bidding_hourly AS f
                {where}
                GROUP BY {dimensions}
                ORDER BY {dimensions}
            """, parameters).fetchdf()
    finally:
        connection.close()
    return views, manifest["monetary_conventions"]
def rate(frame):
    return frame["wins"] / frame["bids"].where(frame["bids"] > 0)
render_page_header("Bidding Efficiency", "Auction Performance · Bidding Strategy · Price Efficiency")
fingerprint = reporting_fingerprint()
filters = render_sidebar_filters(load_filter_options(fingerprint), allow_impression_filters=False,
    key_prefix="bidding")
with st.spinner("Loading bidding performance..."):
    views, monetary = load_bidding_views(filters, fingerprint)
hourly = views["hourly"].copy()
if hourly.empty:
    st.info("No bidding activity matches the selected filters.")
    st.stop()
indigo, light_indigo, teal, violet = "#4F46E5", "#A5B4FC", "#0D9488", "#7C3AED"
divisor = monetary["source_price_to_usd_divisor"] / monetary["impressions_per_cpm"]
bids, wins = hourly["bids"].sum(), hourly["wins"].sum()
render_kpi_group([
    {"label": "Total Bids", "value": format_number(bids)},
    {"label": "Winning Bids", "value": format_number(wins)},
    {"label": "Win Rate", "value": format_percentage(wins / bids if bids else None)},
    {"label": "Avg. Submitted Bid CPM",
        "value": format_currency(hourly["bid_sum"].sum() / bids / divisor if bids else None, decimals=4)},
    {"label": "Avg. Winning Bid CPM",
        "value": format_currency(hourly["win_sum"].sum() / wins / divisor if wins else None, decimals=4)}
], "delivery", columns=5)
st.subheader("Bidding Activity & Win Rate")
hourly["timestamp"] = pd.to_datetime(hourly["date"]) + pd.to_timedelta(hourly["hour"], unit="h")
hourly = hourly.set_index("timestamp").reindex(pd.date_range(hourly["timestamp"].min(),
    hourly["timestamp"].max(), freq="h")).rename_axis("timestamp").reset_index()
figure = go.Figure([
    go.Scatter(x=hourly["timestamp"], y=hourly["bids"], name="Total Bids", mode="lines+markers",
        line=dict(color=indigo), connectgaps=False),
    go.Scatter(x=hourly["timestamp"], y=rate(hourly), name="Win Rate", mode="lines+markers",
        line=dict(color=teal), yaxis="y2", connectgaps=False,
        hovertemplate="%{y:.2%}<extra>Win Rate</extra>")
])
style_chart(figure, y_title="Total Bids", height=340, show_legend=True,
    secondary_y_options=dict(title_text="Win Rate", overlaying="y", side="right", tickformat=".0%",
        showgrid=False, rangemode="tozero"),
    x_options=dict(tickformat="%b %d", dtick=86400000))
render_chart(figure, key="bidding_activity")
left, right = st.columns(2, gap="small")
with left:
    exchange = views["exchange"].copy()
    exchange["advertiser"] = exchange["advertiser"].map(lambda value: format_dimension_label("advertiser",
        value))
    exchange["exchange"] = exchange["exchange"].map(
    lambda value: format_dimension_label("exchange", value).split(" (")[0])
    exchange["rate"] = rate(exchange)
    matrix = exchange.pivot(index="advertiser", columns="exchange", values="rate")
    volume = exchange.pivot(index="advertiser", columns="exchange", values="bids").reindex_like(matrix)
    figure = go.Figure(go.Heatmap(x=matrix.columns, y=matrix.index, z=matrix.values, customdata=volume.values,
        colorscale=[[0, "#F0FDFA"], [1, teal]], zmin=0, zmax=1, colorbar=dict(tickformat=".0%"),
        texttemplate="%{z:.1%}",
            hovertemplate="%{y} · %{x}<br>Win Rate: %{z:.2%}<br>Bids: %{customdata:,.0f}<extra></extra>"))
    style_chart(figure, title="Win Rate by Advertiser & Exchange", height=380,
        y_options=dict(autorange="reversed", showgrid=False))
    render_chart(figure, key="bidding_chart_exchange")
with right:
    daypart = views["daypart"].set_index("hour").reindex(range(24)).reset_index()
    figure = go.Figure([
        go.Bar(
            x=daypart["hour"],
            y=daypart["wins"],
            name="Impressions",
            marker_color="#B4DED7",
            hovertemplate=(
                "Hour %{x}:00<br>"
                "Impressions: %{y:,.0f}"
                "<extra></extra>"
            )
        ),
        go.Scatter(
            x=daypart["hour"],
            y=rate(daypart),
            name="Win Rate",
            mode="lines+markers",
            line=dict(color=teal, width=2.5),
            marker=dict(size=5),
            yaxis="y2",
            connectgaps=False,
            customdata=daypart["bids"],
            hovertemplate=(
                "Hour %{x}:00<br>"
                "Win Rate: %{y:.2%}<br>"
                "Bids: %{customdata:,.0f}"
                "<extra></extra>"
            )
        )
    ])
    style_chart(
        figure,
        title="Impressions & Win Rate by Hour of Day",
        x_title="Hour of Day",
        y_title="Impressions",
        height=380,
        show_legend=True,
        y_tickformat="~s",
        x_options=dict(dtick=2),
        y_options=dict(rangemode="tozero"),
        secondary_y_options=dict(
            title_text="Win Rate",
            overlaying="y",
            side="right",
            tickformat=".0%",
            showgrid=False,
            rangemode="tozero",
            tickfont=dict(color=teal),
            title_font=dict(color=teal)
        )
    )
    render_chart(figure, key="bidding_chart_daypart")
price = views["price"].copy()
price["cpm"] = price["bid_price"] / divisor
left, right = st.columns(2, gap="small")
with left:
    price_dist = price.sort_values("cpm").copy()
    price_dist["price_label"] = price_dist["cpm"].map(
        lambda value: f"${value:.4f}"
    )
    figure = go.Figure([
        go.Bar(
            x=price_dist["wins"],
            y=price_dist["price_label"],
            orientation="h",
            name="Winning Bids",
            marker_color=light_indigo,
            hovertemplate="%{y}<br>Winning Bids: %{x:,.0f}<extra></extra>",
            text=price_dist["wins"],
            texttemplate="%{text:.3s}",
            textposition="inside",
            insidetextanchor="middle",
            textfont=dict(size=11, color="#374151")
        ),
        go.Bar(
            x=price_dist["bids"] - price_dist["wins"],
            y=price_dist["price_label"],
            orientation="h",
            name="Non-winning Bids",
            marker_color=indigo,
            hovertemplate="%{y}<br>Non-winning Bids: %{x:,.0f}<extra></extra>",
            text=price_dist["bids"] - price_dist["wins"],
            texttemplate="%{text:.3s}",
            textposition="inside",
            insidetextanchor="middle",
            textfont=dict(size=11, color="white")
        )
    ])
    style_chart(
        figure,
        title="Bid Price Distribution",
        x_title="Total Bids",
        y_title="Submitted Bid CPM (USD)",
        height=340,
        show_legend=True,
        x_tickformat="~s",
        y_options=dict(
            type="category",
            autorange="reversed",
            showgrid=False
        ),
        layout_options=dict(
            barmode="stack",
            bargap=0.25
        )
    )
    figure.update_layout(
    uniformtext_minsize=10,
    uniformtext_mode="hide"
    )
    figure.update_layout(
        legend_traceorder="normal"
    )
    render_chart(figure, key="bidding_price_distribution")
with right:
    figure = go.Figure(go.Scatter(
        x=price["cpm"],
        y=rate(price),
        mode="markers+text",
            text=price["wins"],
            texttemplate="%{text:,.0f}",
            textposition="top center",
            textfont=dict(size=11, color="#374151"),
        marker=dict(
            color=violet,
            size=price["wins"],
            sizemode="area",
            sizeref=max(2 * price["wins"].max() / 45**2, 1),
            sizemin=5,
            opacity=0.75,
            line=dict(color="white", width=1)
        ),
        customdata=price[["bids", "wins"]].values,
        hovertemplate=(
            "Bid CPM: $%{x:.4f}<br>"
            "Win Rate: %{y:.2%}<br>"
            "Bids: %{customdata[0]:,.0f}<br>"
            "Impressions: %{customdata[1]:,.0f}"
            "<extra></extra>"
        )
    ))
    style_chart(
        figure,
        title="Win Rate vs. Bid Price",
        x_title="Submitted Bid CPM (USD)",
        y_title="Win Rate",
        height=340,
        x_tickformat="$.2f",
        y_tickformat=".0%"
    )
    figure.update_yaxes(
        range=[0, min(1, rate(price).max() + 0.10)]
    )
    
    figure.update_traces(
        cliponaxis=False
    )
    
    render_chart(figure, key="bidding_price_rate")
st.caption(
    'Win rates are weighted by submitted bids. Missing combinations are undefined. Price '
    'relationships are observed associations, not causal effects. All prices are in USD; '
    'only bidding-compatible filters apply.'
)
