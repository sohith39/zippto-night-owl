"""Customer engagement visualisations for Zippto Analytics."""

import pandas as pd
import plotly.graph_objects as go

from components.charts import apply_chart_theme
from utils.theme import COLORS


# ---------------------------------------------------------
# Customer purchasing frequency
# ---------------------------------------------------------

def calculate_frequency_distribution(
    customers: pd.DataFrame
) -> pd.DataFrame:
    """Group customers into interpretable frequency bands."""

    data = customers.copy()

    data["frequency_band"] = pd.cut(
        data["total_orders"],
        bins=[0, 1, 2, 4, 7, float("inf")],
        labels=[
            "1 order",
            "2 orders",
            "3–4 orders",
            "5–7 orders",
            "8+ orders"
        ]
    )

    frequency = (
        data.groupby(
            "frequency_band",
            observed=False
        )
        .agg(
            customers=("customer_key", "size"),
            orders=("total_orders", "sum")
        )
        .reset_index()
    )

    frequency["customer_share"] = (
        frequency["customers"]
        / frequency["customers"].sum()
        * 100
    )

    frequency["order_share"] = (
        frequency["orders"]
        / frequency["orders"].sum()
        * 100
    )

    return frequency


def frequency_distribution_chart(
    customers: pd.DataFrame
):
    """Compare customer share with order share by frequency."""

    frequency = calculate_frequency_distribution(
        customers
    )

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=frequency["frequency_band"].astype(str),
            y=frequency["customer_share"],

            name="Customer share",

            marker_color=COLORS["olive"],

            text=frequency["customer_share"].map(
                lambda value: f"{value:.1f}%"
            ),

            textposition="outside",

            customdata=frequency["customers"],

            hovertemplate=(
                "<b>%{x}</b><br>"
                "Customers: %{customdata:,.0f}<br>"
                "Customer share: %{y:.2f}%"
                "<extra></extra>"
            )
        )
    )

    fig.add_trace(
        go.Bar(
            x=frequency["frequency_band"].astype(str),
            y=frequency["order_share"],

            name="Order share",

            marker_color=COLORS["orange"],

            text=frequency["order_share"].map(
                lambda value: f"{value:.1f}%"
            ),

            textposition="outside",

            customdata=frequency["orders"],

            hovertemplate=(
                "<b>%{x}</b><br>"
                "Orders: %{customdata:,.0f}<br>"
                "Order share: %{y:.2f}%"
                "<extra></extra>"
            )
        )
    )

    fig = apply_chart_theme(fig, height=350)

    maximum = frequency[
        ["customer_share", "order_share"]
    ].max().max()

    fig.update_layout(
        barmode="group",
        bargap=0.25,
        bargroupgap=0.12
    )

    fig.update_yaxes(
        ticksuffix="%",
        range=[0, max(maximum * 1.25, 10)]
    )

    return fig


# ---------------------------------------------------------
# Active purchasing weeks
# ---------------------------------------------------------

def calculate_active_weeks(
    customers: pd.DataFrame,
    available_weeks: int
) -> pd.DataFrame:
    """Calculate the distribution of distinct active weeks."""

    active = (
        customers.groupby("active_weeks")
        .size()
        .reindex(
            range(1, available_weeks + 1),
            fill_value=0
        )
        .reset_index(name="customers")
    )

    active["customer_share"] = (
        active["customers"]
        / len(customers)
        * 100
    )

    return active


def active_weeks_chart(
    customers: pd.DataFrame,
    available_weeks: int
):
    """Show purchasing persistence across selected weeks."""

    active = calculate_active_weeks(
        customers,
        available_weeks
    )

    # Highlight customers active across multiple weeks.
    colours = [
        COLORS["neutral"]
        if week == 1
        else COLORS["olive"]
        for week in active["active_weeks"]
    ]

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=active["active_weeks"],

            y=active["customers"],

            marker_color=colours,

            text=active["customer_share"].map(
                lambda value: f"{value:.1f}%"
            ),

            textposition="outside",

            customdata=active["customer_share"],

            hovertemplate=(
                "<b>%{x} active weeks</b><br>"
                "Customers: %{y:,.0f}<br>"
                "Customer share: %{customdata:.2f}%"
                "<extra></extra>"
            ),

            cliponaxis=False
        )
    )

    fig = apply_chart_theme(fig, height=350)

    fig.update_layout(
        showlegend=False,
        bargap=0.35,
        hovermode="closest"
    )

    fig.update_xaxes(
        title_text="Distinct active weeks",
        tickmode="array",
        tickvals=active["active_weeks"].tolist()
    )

    fig.update_yaxes(
        tickformat=",",
        range=[
            0,
            max(active["customers"].max() * 1.25, 1)
        ]
    )

    return fig