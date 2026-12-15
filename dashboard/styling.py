"""Shared visual styling for Programmatic Advertising Analytics."""

from pathlib import Path
import streamlit as st
from html import escape

PROJECT_TITLE = "Programmatic Advertising Analytics & Optimization"


# Dashboard color palette

COLORS = {
    "primary": "#6366F1",
    "primary_light": "#EEF2FF",
    "positive": "#0D9488",
    "negative": "#DC2626",
    "warning": "#D97706",
    "text": "#1F2937",
    "secondary_text": "#64748B",
    "background": "#FFFFFF",
    "sidebar": "#F5F6FA",
    "border": "#E2E8F0",
    "grid": "#E5E7EB"
}

CHART_COLORS = [
    "#6366F1",
    "#0D9488",
    "#F59E0B",
    "#8B5CF6",
    "#3B82F6",
    "#EC4899",
    "#64748B"
]


# Shared dashboard typography

FONT_FAMILY = "Arial, sans-serif"

FONT_SIZES = {
    "page_title": 30,
    "section_title": 22,
    "chart_title": 16,
    "body": 14,
    "caption": 12,
    "kpi_label": 18,
    "kpi_value": 32
}


KPI_GROUPS = {
    "delivery": ("Bidding & Delivery", "#4F46E5", "#F5F5FF"),
    "engagement": ("Engagement & Conversion", "#0D9488", "#F0FDFA"),
    "media": ("Media Cost Efficiency", "#2563EB", "#EFF6FF"),
    "efficiency": ("Bidding & Pricing Efficiency", "#7C3AED", "#F8F5FF"),
    "reach": ("Audience Summary", "#0D9488", "#F0FDFA"),
    "optimization": ("Optimization Scenario", "#0D9488", "#F0FDFA")
}


def kpi_group_css():
    rules = []
    for key, (_, color, background) in KPI_GROUPS.items():
        rules.append(f"""
            .st-key-kpi_{key} {{
                background: {background};
                padding: 12px;
                border-radius: 10px;
            }}
            .st-key-kpi_{key} [data-testid="stMetric"] {{
                min-height: 90px;
                box-sizing: border-box;
                background: #FFFFFF;
                border-top: 3px solid {color};
                border-radius: 8px;
            }}
            .st-key-kpi_{key} .kpi-group-heading {{
                color: {color};
                font-size: 21px;
                font-weight: 650;
                margin: 0;
            }}
        """)
    return "\n".join(rules)


def apply_dashboard_style():
    """Apply shared dashboard spacing and component styling."""

    st.markdown(f"""
        <style>

        /* Main dashboard content */

        .block-container {{
            padding-top: 3.25rem;
            padding-bottom: 2rem;
        }}

        h1 {{
            font-size: {FONT_SIZES["page_title"]}px;
            color: {COLORS["text"]};
            font-weight: 650;
        }}

        h2 {{
            font-size: {FONT_SIZES["section_title"]}px;
            color: {COLORS["text"]};
            font-weight: 600;
        }}

        h3 {{
            font-size: {FONT_SIZES["chart_title"]}px;
            color: {COLORS["text"]};
            font-weight: 600;
        }}

        /* KPI typography */

        [data-testid="stMetricLabel"] {{
            color: {COLORS["secondary_text"]};
            font-size: {FONT_SIZES["kpi_label"]}px;
        }}

        [data-testid="stMetricValue"] {{
            font-size: {FONT_SIZES["kpi_value"]}px;
            font-weight: 600;
            color: {COLORS["text"]};
            font-variant-numeric: tabular-nums;
        }}

        /* Grouped KPI cards retain native metric tooltips. */
        {kpi_group_css()}

        .story-panel {{ padding: 10px 12px; border-radius: 10px; box-sizing: border-box; }}
        .story-heading {{ color: var(--accent); font-size: 21px; font-weight: 650; margin-bottom: 8px; }}
        .story-grid {{ display: grid; gap: 12px; align-items: stretch; }}
        .story-card {{ min-height: 132px;
            box-sizing: border-box;
            background: white;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
            padding: 10px 14px;
            min-width: 0;
            display: flex;
            flex-direction: column;
            justify-content: flex-start;
            }}
        .story-label {{ font-size: 18px !important;
            font-weight: 600;
            color: var(--accent);
            line-height: 1.25;
            min-height: 45px;
            }}
        .story-value {{ font-size: 32px !important;
            font-weight: 650;
            color: var(--accent);
            line-height: 1.3;
            font-variant-numeric: tabular-nums;
            overflow-wrap: anywhere;
            }}
        .story-note {{ font-size: 14px; color: #475569; min-height: 20px; line-height: 1.2; }}
        @media (max-width: 900px) {{ .story-grid {{ grid-template-columns: repeat(2,minmax(0,1fr)) !important;
            }} .story-card {{ height: auto;
            min-height: 132px;
            }} }}

        /* Dashboard header */

        .dashboard-brand {{
            color: {COLORS["primary"]};
            font-size: 40px;
            font-family: {FONT_FAMILY};
            font-weight: 650;
            letter-spacing: 0;
            margin-bottom: 0;
            line-height: 1.4;
            padding: 2px 2px 0;
            overflow: visible;
        }}

        .dashboard-accent {{
            height: 3px;
            background: {COLORS["primary"]};
            border-radius: 2px;
            margin-top: 8px;
            margin-bottom: 4px;
        }}


        [data-testid="stMetricLabel"] p {{
            font-size: {FONT_SIZES["kpi_label"]}px;
            white-space: normal;
            font-weight: 600;
        }}

        </style>
    """, unsafe_allow_html=True)


def render_page_header(title, subtitle=None):
    """Render a consistent dashboard page header."""

    st.markdown(
        '<div class="dashboard-brand">'
        f'{escape(PROJECT_TITLE)}'
        '</div>',
        unsafe_allow_html=True
    )

    st.title(title)

    if subtitle:
        st.caption(subtitle)

    st.markdown(
        '<div class="dashboard-accent"></div>',
        unsafe_allow_html=True
    )


def render_kpi_card(container, label, value, help_text=None, delta=None):
    """Render a bordered KPI card using native Streamlit components."""

    container.metric(
        label=label,
        value=value,
        help=help_text,
        delta=delta,
        delta_color="off",
        border=True
    )


def render_kpi_grid(kpis, columns=3):
    """Render KPI cards in a consistent column layout."""

    if columns < 1:
        raise ValueError("KPI grid requires at least one column.")

    for start in range(0, len(kpis), columns):

        row_kpis = kpis[start:start + columns]
        containers = st.columns(columns)

        for container, kpi in zip(containers, row_kpis):

            render_kpi_card(
                container,
                label=kpi["label"],
                value=kpi["value"],
                help_text=kpi.get("help"),
                delta=kpi.get("delta")
            )

def render_kpi_group(kpis, group, columns=4):
    """Render compact, equal-height HTML cards with descriptive annotations."""
    title, color, background = KPI_GROUPS[group]
    cards = []
    for kpi in kpis:
        label = escape(str(kpi["label"]))
        value = escape(str(kpi["value"]))
        help_text = escape(str(kpi.get("help") or ""), quote=True)
        note = escape(str(kpi.get("annotation") or ""))
        cards.append(f'<div class="story-card" title="{help_text}">'
                     f'<div class="story-label">{label}</div>'
                     f'<div class="story-value">{value}</div>'
                     f'<div class="story-note">{note}</div></div>')
    layout = f"repeat({columns}, minmax(0, 1fr))"
    st.markdown(
        f'<section class="story-panel" style="--accent:{color};background:{background}">'
        f'<div class="story-heading">{escape(title)}</div>'
        f'<div class="story-grid" style="grid-template-columns:{layout}">'
        + "".join(cards) + '</div></section>',
        unsafe_allow_html=True
    )


# Shared chart spacing: external or top-aligned titles need the same KPI clearance.
CHART_KPI_GAP = 12


def render_chart_row_gap():
    st.markdown(f'<div style="height: {CHART_KPI_GAP}px;"></div>', unsafe_allow_html=True)


# Shared Plotly chart formatting

PLOT_CONFIG = {
    "displaylogo": False,
    "responsive": True,
    "scrollZoom": False
}


def style_chart(
    fig,
    title=None,
    x_title=None,
    y_title=None,
    height=360,
    show_legend=False,
    hovermode="closest",
    x_tickformat=None,
    y_tickformat=None,
    layout_options=None,
    x_options=None,
    y_options=None,
    secondary_y_options=None
):
    """Apply consistent dashboard styling to a Plotly figure."""

    layout = dict(
        template="plotly_white",
        title=dict(
            text=title if title is not None else fig.layout.title.text,
            font=dict(
                size=FONT_SIZES["chart_title"],
                color=COLORS["text"]
            ),
            x=0,
            xanchor="left"
        ),
        font=dict(
            family=FONT_FAMILY,
            size=FONT_SIZES["body"],
            color=COLORS["text"]
        ),
        colorway=CHART_COLORS,
        paper_bgcolor=COLORS["background"],
        plot_bgcolor=COLORS["background"],
        height=height,
        autosize=True,
        margin=dict(
            l=20,
            r=20,
            t=55,
            b=25
        ),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=12)
        ),
        hovermode=hovermode,
        hoverlabel=dict(
            bgcolor=COLORS["background"],
            bordercolor=COLORS["border"],
            font=dict(
                size=13,
                color=COLORS["text"]
            )
        )
    )

    x_axis = dict(
        showgrid=False,
        zeroline=False,
        showline=True,
        linecolor=COLORS["border"],
        tickfont=dict(
            size=12,
            color=COLORS["secondary_text"]
        ),
        automargin=True
    )

    y_axis = dict(
        showgrid=True,
        gridcolor=COLORS["grid"],
        zeroline=False,
        tickfont=dict(
            size=12,
            color=COLORS["secondary_text"]
        ),
        automargin=True
    )

    if x_title is not None:
        x_axis["title_text"] = x_title

    if y_title is not None:
        y_axis["title_text"] = y_title

    if x_tickformat is not None:
        x_axis["tickformat"] = x_tickformat

    if y_tickformat is not None:
        y_axis["tickformat"] = y_tickformat

    # Merge nested options before applying the final chart configuration.
    for name, value in (layout_options or {}).items():
        if isinstance(value, dict) and isinstance(layout.get(name), dict):
            layout[name] = layout[name] | value
        else:
            layout[name] = value
    fig.update_layout(**layout)
    fig.update_xaxes(**(x_axis | (x_options or {})))
    if secondary_y_options is None:
        fig.update_yaxes(**(y_axis | (y_options or {})))
    else:
        fig.update_layout(
            yaxis=y_axis | (y_options or {}),
            yaxis2=y_axis | secondary_y_options
        )
    return fig


def render_chart(fig, key=None):
    """Render a Plotly chart using shared dashboard settings."""

    st.plotly_chart(
        fig,
        width="stretch",
        config=PLOT_CONFIG,
        key=key
    )
