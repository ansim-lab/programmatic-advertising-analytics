"""Shared KPI calculations and formatting functions."""

import math


def safe_divide(numerator, denominator):
    """Return a valid ratio or None when undefined."""

    if numerator is None or denominator is None:
        return None

    numerator = float(numerator)
    denominator = float(denominator)

    if not math.isfinite(numerator) or not math.isfinite(denominator):
        return None

    if denominator <= 0:
        return None

    return numerator / denominator


def calculate_bidding_kpis(measures):
    """Calculate bidding KPIs from aggregated measures."""

    return {
        "win_rate": safe_divide(
            measures["won_bid_count"],
            measures["bid_count"]
        )
    }


def calculate_impression_kpis(measures, monetary_conventions):
    """Calculate delivery, engagement and media cost KPIs."""

    price_divisor = monetary_conventions[
        "source_price_to_usd_divisor"
    ]

    impressions_per_cpm = monetary_conventions[
        "impressions_per_cpm"
    ]

    eligible_impressions = measures["cost_eligible_impressions"]

    media_cost = (
        safe_divide(measures["paying_price_sum"], price_divisor)
        if eligible_impressions > 0 else None
    )

    cost_per_impression = safe_divide(
        media_cost,
        eligible_impressions
    )

    return {
        "media_cost": media_cost,
        "ctr": safe_divide(
            measures["click_count"],
            measures["impression_count"]
        ),
        "cvr": safe_divide(
            measures["converted_impressions"],
            measures["clicked_impressions"]
        ),
        "cpm": (
            cost_per_impression * impressions_per_cpm
            if cost_per_impression is not None else None
        ),
        "cpc": safe_divide(
            media_cost,
            measures["cost_eligible_clicks"]
        ),
        "cpa": safe_divide(
            media_cost,
            measures["cost_eligible_converted_impressions"]
        ),
        "user_id_coverage": safe_divide(
            measures["impressions_with_user_id"],
            measures["impression_count"]
        ),
        "cost_coverage": safe_divide(
            eligible_impressions,
            measures["impression_count"]
        )
    }


def calculate_reach_kpis(measures):
    """Calculate reach and frequency KPIs."""

    return {
        "average_frequency": safe_divide(
            measures["identified_impressions"],
            measures["distinct_user_ids"]
        ),
        "user_id_coverage": safe_divide(
            measures["identified_impressions"],
            measures["total_impressions"]
        )
    }


def format_number(value, decimals=0):
    """Format numeric KPI values."""

    if value is None or not math.isfinite(float(value)):
        return "N/A"

    return f"{value:,.{decimals}f}"


def format_percentage(value, decimals=2):
    """Format numeric ratios as percentages."""

    if value is None or not math.isfinite(float(value)):
        return "N/A"

    return f"{value:.{decimals}%}"


def format_currency(value, decimals=2):
    """Format monetary KPI values in USD."""

    if value is None or not math.isfinite(float(value)):
        return "N/A"

    return f"${value:,.{decimals}f}"
