"""Programmatic Advertising Analytics application entry point."""
import streamlit as st
from styling import PROJECT_TITLE, apply_dashboard_style
from data_access import create_connection, reporting_fingerprint
from pathlib import Path

st.set_page_config(
    page_title=PROJECT_TITLE,
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)
logo_path = Path(__file__).resolve().parent.parent / "images" / "Ansim Analytics Orbit Logo.png"
if logo_path.is_file():
    st.logo(str(logo_path), size="large")
    st.markdown(
        "<style>"
        "[data-testid='stSidebarHeader'] {min-height: 3.5rem; height: 3.5rem; position: relative; "
        "justify-content: center; align-items: center; border-bottom: 1px solid #E2E8F0; "
        "margin: 0 0.8rem 0.15rem; padding: 0 !important;}"
        "[data-testid='stSidebarHeader'] a:has([data-testid='stLogo']) {"
        "display: flex; justify-content: center; width: 100%;}"
        "[data-testid='stLogo'] {height: 4.5rem !important; max-height: 4.5rem !important; "
        "width: 9rem !important; max-width: 100% !important; object-fit: contain; "
        "object-position: center; margin: 0 auto !important;}"
        "[data-testid='stSidebarCollapseButton'] {position: absolute; right: 0; top: 0.3rem;}"
        "</style>", unsafe_allow_html=True
    )
@st.cache_data(show_spinner=False)
def load_project_summary(fingerprint):
    connection = create_connection()
    try:
        start, end, bids = connection.execute(
            "SELECT MIN(date), MAX(date), SUM(bid_count) FROM agg_bidding_hourly"
        ).fetchone()
        imp_start, imp_end, impressions = connection.execute(
            "SELECT MIN(date), MAX(date), SUM(impression_count) FROM agg_impression_hourly"
        ).fetchone()
        dates = [value for value in (start, end, imp_start, imp_end) if value is not None]
        period = f"{min(dates):%b %d, %Y} – {max(dates):%b %d, %Y}" if dates else "Unavailable"
        return period, int(bids or 0), int(impressions or 0)
    finally:
        connection.close()

pages = [
    st.Page(
        "pages/01_Executive_Overview.py",
        title='Executive Overview',
        icon=':material/dashboard:',
        url_path='executive-overview',
        default=True
    ),
    st.Page(
        "pages/02_Bidding_Efficiency.py",
        title='Bidding Efficiency',
        icon=':material/gavel:',
        url_path='bidding-efficiency',
        default=False
    ),
    st.Page(
        "pages/03_Media_Cost_Efficiency.py",
        title='Media Cost Efficiency',
        icon=':material/payments:',
        url_path='media-cost-efficiency',
        default=False
    ),
    st.Page(
        "pages/04_Inventory_Commercial_Performance.py",
        title='Inventory & Commercial',
        icon=':material/layers:',
        url_path='inventory-commercial-performance',
        default=False
    ),
    st.Page(
        "pages/05_Targeting_Performance.py",
        title='Targeting Performance',
        icon=':material/target:',
        url_path='targeting-performance',
        default=False
    ),
    st.Page(
        "pages/06_Reach_and_Frequency.py",
        title='Reach & Frequency',
        icon=':material/groups:',
        url_path='reach-frequency',
        default=False
    ),
    st.Page(
        "pages/07_Optimization_Simulator.py",
        title='Optimization Simulator',
        icon=':material/tune:',
        url_path='optimization-simulator',
        default=False
    )
]
navigation = st.navigation(pages, position="hidden")
with st.sidebar:
    period, bids, impressions = load_project_summary(reporting_fingerprint())
    st.markdown(
        f'<div style="font-size:0.82rem;line-height:1.35;padding:0 0 0.35rem;">'
        f'<div style="font-weight:650;margin-bottom:0.3rem;">{PROJECT_TITLE}</div>'
        '<div style="margin-bottom:0.35rem;opacity:0.8;">Advertising performance, media cost '
        'efficiency and historical optimization.</div>'
        '<div><b>Data source:</b> <a href="https://arxiv.org/abs/1407.7073" '
        'target="_blank" rel="noopener noreferrer">iPinYou RTB Dataset</a></div>'
        f'<div style="opacity:0.8;">{period}</div>'
        f'<div style="opacity:0.8;">{bids / 1e6:.2f}M bids · {impressions / 1e6:.2f}M impressions</div>'
        '</div>', unsafe_allow_html=True
    )
    st.markdown('<div style="border-top:1px solid #E2E8F0;margin:0.2rem 0 0.35rem;"></div>',
                unsafe_allow_html=True)
    st.markdown(
        "<style>"
        ".st-key-project_navigation [data-testid='stPageLink-NavLink'] "
        "{min-height: 1.85rem; padding: 0.22rem 0.5rem !important; font-weight: 650 !important;}"
        ".st-key-project_navigation [data-testid='stVerticalBlock'] {gap: 0.20rem !important;}"
        ".st-key-project_navigation [data-testid='stPageLink'] p "
        "{font-weight: 650 !important; font-size: 0.875rem;}"
        "</style>", unsafe_allow_html=True
    )
    with st.container(key="project_navigation", gap="small"):
        for page in pages:
            st.page_link(page, label=page.title, icon=page.icon)
    st.markdown('<div style="border-top:1px solid #D1D5DB;margin:0.1rem 0;"></div>',
                unsafe_allow_html=True)
apply_dashboard_style()
navigation.run()
