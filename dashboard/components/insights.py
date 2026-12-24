"""Dynamic financial insights for the executive dashboard."""

from html import escape

import pandas as pd
import streamlit as st

from components.metrics import format_currency
from utils.theme import COLORS


def render_executive_insight(
    orders: pd.DataFrame,
    metrics: dict
) -> None:
    """Explain financial performance within the selected population."""

    if orders.empty:
        return

    # Calculate financial performance for the current selection.
    total_cm = metrics["total_cm"]
    cm_per_order = metrics["cm_per_order"]

    variable_cm = orders["variable_contribution"].sum()
    store_cost = orders["allocated_store_cost"].sum()

    # Separate daytime and nighttime performance.
    day_orders = orders[orders["hour_band"] == "Day"]
    night_orders = orders[orders["hour_band"] == "Night"]

    day_cm = day_orders["contribution_margin"].sum()
    night_cm = night_orders["contribution_margin"].sum()

    night_share = len(night_orders) / len(orders) * 100

    # Scenario 1: Overall profitability conceals nighttime losses.
    if (
        not day_orders.empty
        and not night_orders.empty
        and day_cm > 0
        and night_cm < 0
        and total_cm > 0
    ):

        headline = "Daytime profitability masks nighttime losses"

        description = (
            f"Night delivery accounts for {night_share:.2f}% "
            f"of delivered orders but generated a contribution "
            f"loss of {format_currency(abs(night_cm))}. "
            f"Daytime orders generated "
            f"{format_currency(day_cm)} in positive contribution."
        )

        accent = COLORS["orange_dark"]
        background = COLORS["orange_light"]

    # Scenario 2: Variable contribution is positive,
    # but allocated store costs result in a loss.
    elif total_cm < 0 and variable_cm > 0:

        headline = "Store costs exceed variable contribution"

        description = (
            f"Orders generated {format_currency(variable_cm)} "
            f"before store costs. Allocated operating costs of "
            f"{format_currency(store_cost)} resulted in a "
            f"contribution loss of {format_currency(abs(total_cm))}, "
            f"equivalent to {format_currency(abs(cm_per_order))} "
            f"per order."
        )

        accent = COLORS["orange_dark"]
        background = COLORS["orange_light"]

    # Scenario 3: Variable contribution is non-positive.
    elif total_cm < 0:

        headline = "Variable contribution cannot cover operating costs"

        description = (
            f"The selected orders generated a variable contribution "
            f"of {format_currency(variable_cm)} and a total "
            f"contribution loss of {format_currency(abs(total_cm))}."
        )

        accent = COLORS["negative"]
        background = COLORS["negative_light"]

    # Scenario 4: Break-even performance.
    elif abs(total_cm) < 0.005:

        headline = "Selected orders are at break-even"

        description = (
            "Revenue covers the included variable and "
            "allocated operating costs."
        )

        accent = COLORS["olive_dark"]
        background = COLORS["olive_light"]

    # Scenario 5: Positive financial performance.
    else:

        headline = "Positive contribution margin"

        description = (
            f"The selected orders generated "
            f"{format_currency(total_cm)} in contribution, "
            f"averaging {format_currency(cm_per_order)} per order "
            f"after the included operating costs."
        )

        accent = COLORS["olive_dark"]
        background = COLORS["olive_light"]

    # Render the insight directly as HTML.
    # Escaping text keeps the presentation separate from the content.

    insight_html = f"""
    <div style="
        background-color: {background};
        border-left: 4px solid {accent};
        border-radius: 12px;
        padding: 18px 24px;
        margin: 8px 0 12px 0;
    ">

        <div style="
            color: {accent};
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.13em;
            margin-bottom: 6px;
        ">
            PERFORMANCE INSIGHT
        </div>

        <div style="
            color: {COLORS['text']};
            font-size: 1.05rem;
            font-weight: 650;
            margin-bottom: 5px;
        ">
            {escape(headline)}
        </div>

        <div style="
            color: {COLORS['text']};
            font-size: 0.90rem;
            line-height: 1.6;
        ">
            {escape(description)}
        </div>

    </div>
    """

    _ = st.html(insight_html)