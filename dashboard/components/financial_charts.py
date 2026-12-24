"""Financial visualisations for the unit economics dashboard."""

import pandas as pd
import plotly.graph_objects as go

from components.charts import apply_chart_theme
from utils.theme import COLORS


def contribution_waterfall(orders: pd.DataFrame):
    """Explain contribution margin through per-order components."""

    order_count = len(orders)

    # Calculate using unrounded financial totals.
    merchandise_margin = (
        orders["merchandise_margin"].sum() / order_count
    )

    delivery_fee = (
        orders["delivery_fee"].sum() / order_count
    )

    net_revenue = (
        orders["net_revenue"].sum() / order_count
    )

    rider_cost = (
        orders["rider_cost"].sum() / order_count
    )

    packaging_cost = (
        orders["packaging_cost"].sum() / order_count
    )

    variable_cm = (
        orders["variable_contribution"].sum() / order_count
    )

    store_cost = (
        orders["allocated_store_cost"].sum() / order_count
    )

    final_cm = (
        orders["contribution_margin"].sum() / order_count
    )

    # Subtotal bars are calculated by Plotly from preceding flows.
    # They must not be added again as revenue or expenditure.
    measures = [
        "absolute",
        "relative",
        "total",
        "relative",
        "relative",
        "total",
        "relative",
        "total"
    ]

    categories = [
        "Goods<br>margin",
        "Delivery<br>fee",
        "Net<br>revenue",
        "Rider<br>cost",
        "Packaging",
        "Variable<br>CM",
        "Store<br>cost",
        "Final<br>CM"
    ]

    values = [
        merchandise_margin,
        delivery_fee,
        0,
        -rider_cost,
        -packaging_cost,
        0,
        -store_cost,
        0
    ]

    displayed_values = [
        merchandise_margin,
        delivery_fee,
        net_revenue,
        -rider_cost,
        -packaging_cost,
        variable_cm,
        -store_cost,
        final_cm
    ]

    labels = [
        f"₹{value:,.2f}"
        if value >= 0
        else f"−₹{abs(value):,.2f}"
        for value in displayed_values
    ]

    fig = go.Figure(
        go.Waterfall(
            orientation="v",

            measure=measures,
            x=categories,
            y=values,

            text=labels,
            textposition="outside",

            textfont=dict(
                size=12,
                color=COLORS["text"]
            ),

            increasing=dict(
                marker=dict(
                    color=COLORS["positive"]
                )
            ),

            decreasing=dict(
                marker=dict(
                    color=COLORS["negative"]
                )
            ),

            totals=dict(
                marker=dict(
                    color=COLORS["olive_dark"]
                )
            ),

            connector=dict(
                line=dict(
                    color=COLORS["neutral"],
                    width=1,
                    dash="dot"
                )
            ),

            customdata=labels,

            hovertemplate=(
                "<b>%{x}</b><br>"
                "%{customdata} per order"
                "<extra></extra>"
            ),

            cliponaxis=False
        )
    )

    fig = apply_chart_theme(fig, height=405)

    # Reserve space for labels above and below the waterfall.
    running_values = [
        0,
        merchandise_margin,
        net_revenue,
        net_revenue - rider_cost,
        variable_cm,
        final_cm
    ]

    lower = min(running_values)
    upper = max(running_values)

    padding = max((upper - lower) * 0.20, 10)

    fig.update_layout(
        showlegend=False,
        waterfallgap=0.32,
        hovermode="closest"
    )

    fig.update_yaxes(
        tickprefix="₹",
        range=[lower - padding, upper + padding],
        zeroline=True,
        zerolinecolor=COLORS["neutral"],
        zerolinewidth=1.3
    )

    fig.update_xaxes(
        tickfont=dict(size=11)
    )

    return fig