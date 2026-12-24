"""Reusable Plotly visualisations for Zippto Analytics."""

import pandas as pd
import plotly.graph_objects as go

from utils.theme import COLORS, CHART_COLORS


def apply_chart_theme(fig, height=340):
    """Apply consistent styling across dashboard charts."""

    fig.update_layout(
        height=height,

        margin=dict(
            l=15,
            r=20,
            t=30,
            b=20
        ),

        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",

        font=dict(
            family="Inter, Arial, sans-serif",
            size=12,
            color=COLORS["text_secondary"]
        ),

        hoverlabel=dict(
            bgcolor=COLORS["surface"],
            font_color=COLORS["text"],
            font_size=13,
            bordercolor=COLORS["border"]
        ),

        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=12)
        ),

        hovermode="x unified"
    )

    fig.update_xaxes(
        showgrid=False,
        showline=False,
        zeroline=False,
        fixedrange=True
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor=COLORS["grid"],
        gridwidth=1,
        showline=False,
        zeroline=False,
        fixedrange=True
    )

    return fig


# ---------------------------------------------------------
# Weekly demand
# ---------------------------------------------------------

def weekly_order_chart(
    orders: pd.DataFrame,
    indexed: bool = False
):
    """Compare weekly order volume or indexed demand."""

    weekly = (
        orders.groupby(
            ["launch_week", "hour_band"],
            observed=True
        )
        .size()
        .reset_index(name="orders")
        .sort_values("launch_week")
    )

    fig = go.Figure()

    for band in ["Day", "Night"]:

        band_data = weekly[
            weekly["hour_band"] == band
        ].copy()

        if band_data.empty:
            continue

        # Index each series against its first observed week.
        # An index of 110 represents 10% higher demand.
        baseline = band_data["orders"].iloc[0]
        baseline_week = int(
            band_data["launch_week"].iloc[0]
        )

        band_data["demand_index"] = (
            band_data["orders"] / baseline * 100
        )

        # Preserve gaps between non-consecutive selected weeks.
        band_data = (
            band_data
            .set_index("launch_week")
            .reindex(range(1, 9))
            .reset_index()
        )

        if indexed:

            y_values = band_data["demand_index"]

            hover_text = (
                f"{band}: "
                "%{y:.1f} index"
                "<br>Orders: %{customdata:,.0f}"
                f"<br>Base: Week {baseline_week}"
                "<extra></extra>"
            )

        else:

            y_values = band_data["orders"]

            hover_text = (
                f"{band}: "
                "%{y:,.0f} orders"
                "<extra></extra>"
            )

        fig.add_trace(
            go.Scatter(
                x=band_data["launch_week"],
                y=y_values,

                customdata=band_data["orders"],

                name=band,
                mode="lines+markers",
                connectgaps=False,

                line=dict(
                    color=CHART_COLORS[band],
                    width=3
                ),

                marker=dict(
                    size=8,
                    color=CHART_COLORS[band],
                    line=dict(
                        color="#FFFFFF",
                        width=2
                    )
                ),

                hovertemplate=hover_text
            )
        )

    fig = apply_chart_theme(fig)

    fig.update_xaxes(
        tickmode="array",
        tickvals=list(range(1, 9)),
        ticktext=[f"W{i}" for i in range(1, 9)],
        range=[0.7, 8.3]
    )

    if indexed:

        fig.add_hline(
            y=100,
            line_dash="dot",
            line_color=COLORS["neutral"],
            line_width=1.5
        )

        fig.update_yaxes(
            title_text="Demand index",
            tickformat=".1f"
        )

    else:

        fig.update_yaxes(
            tickformat=",",
            rangemode="tozero"
        )

    return fig


# ---------------------------------------------------------
# Geographical profitability
# ---------------------------------------------------------

def city_margin_chart(orders: pd.DataFrame):
    """Compare contribution margin per order across cities."""

    city_summary = (
        orders.groupby("city", as_index=False)
        .agg(
            total_cm=("contribution_margin", "sum"),
            orders=("customer_key", "size")
        )
    )

    city_summary["cm_per_order"] = (
        city_summary["total_cm"]
        / city_summary["orders"]
    )

    city_summary = city_summary.sort_values(
        "cm_per_order"
    )

    bar_colors = [
        COLORS["positive"] if value >= 0
        else COLORS["negative"]
        for value in city_summary["cm_per_order"]
    ]

    labels = [
        f"₹{value:,.2f}" if value >= 0
        else f"−₹{abs(value):,.2f}"
        for value in city_summary["cm_per_order"]
    ]

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=city_summary["cm_per_order"],
            y=city_summary["city"],

            orientation="h",

            marker_color=bar_colors,

            text=labels,
            textposition="outside",

            textfont=dict(
                size=12,
                color=COLORS["text"]
            ),

            customdata=city_summary[
                ["orders", "total_cm"]
            ].to_numpy(),

            hovertemplate=(
                "<b>%{y}</b><br>"
                "CM/order: ₹%{x:,.2f}<br>"
                "Orders: %{customdata[0]:,.0f}<br>"
                "Total CM: ₹%{customdata[1]:,.2f}"
                "<extra></extra>"
            ),

            cliponaxis=False
        )
    )

    fig = apply_chart_theme(fig)

    minimum = min(city_summary["cm_per_order"].min(), 0)
    maximum = max(city_summary["cm_per_order"].max(), 0)

    padding = max((maximum - minimum) * 0.28, 1)

    fig.update_layout(
        showlegend=False,
        bargap=0.45,
        hovermode="closest"
    )

    fig.update_xaxes(
        range=[minimum - padding, maximum + padding],
        tickprefix="₹",
        showgrid=True,
        gridcolor=COLORS["grid"],
        zeroline=True,
        zerolinecolor=COLORS["neutral"],
        zerolinewidth=1
    )

    fig.update_yaxes(
        showgrid=False
    )

    return fig


# ---------------------------------------------------------
# Hourly demand distribution
# ---------------------------------------------------------

def hourly_demand_chart(orders: pd.DataFrame):
    """Display delivered order volumes by local order hour."""

    selected_bands = set(orders["hour_band"].unique())

    # Restrict the displayed hours to the selected hour band.
    if selected_bands == {"Night"}:
        hours = list(range(4))

    elif selected_bands == {"Day"}:
        hours = list(range(4, 24))

    else:
        hours = list(range(24))

    hourly = (
        orders.groupby("order_hour")
        .size()
        .reindex(hours, fill_value=0)
        .reset_index(name="orders")
    )

    hourly["order_share"] = (
        hourly["orders"] / len(orders) * 100
    )

    hourly["hour_label"] = hourly["order_hour"].apply(
        lambda hour: (
            f"{hour % 12 or 12} "
            f"{'AM' if hour < 12 else 'PM'}"
        )
    )

    hourly["band"] = hourly["order_hour"].apply(
        lambda hour: "Night" if hour < 4 else "Day"
    )

    fig = go.Figure()

    for band in ["Day", "Night"]:

        band_data = hourly[hourly["band"] == band]

        if band_data.empty:
            continue

        fig.add_trace(
            go.Bar(
                x=band_data["order_hour"],
                y=band_data["orders"],

                name=band,

                marker_color=CHART_COLORS[band],

                customdata=band_data[
                    ["hour_label", "order_share"]
                ].to_numpy(),

                hovertemplate=(
                    "<b>%{customdata[0]} IST</b><br>"
                    "Orders: %{y:,.0f}<br>"
                    "Share: %{customdata[1]:.2f}%"
                    "<extra></extra>"
                )
            )
        )

    fig = apply_chart_theme(fig)

    # Reduce label density when all hours are displayed.
    tick_hours = hours if len(hours) <= 6 else hours[::2]

    tick_labels = [
        f"{hour % 12 or 12} "
        f"{'AM' if hour < 12 else 'PM'}"
        for hour in tick_hours
    ]

    fig.update_layout(
        barmode="overlay",
        bargap=0.25,
        hovermode="closest"
    )

    fig.update_xaxes(
        tickmode="array",
        tickvals=tick_hours,
        ticktext=tick_labels,
        tickangle=-35 if len(hours) > 6 else 0,
        range=[min(hours) - 0.7, max(hours) + 0.7]
    )

    fig.update_yaxes(
        tickformat=",",
        rangemode="tozero"
    )

    return fig


# ---------------------------------------------------------
# Delivery performance
# ---------------------------------------------------------

def delivery_performance_chart(orders: pd.DataFrame):
    """Compare actual delivery speed with promised timelines."""

    delivery = (
        orders.groupby("hour_band", as_index=False)
        .agg(
            promised=("promised_minutes", "mean"),
            actual=("delivered_minutes", "mean"),
            on_time=("is_on_time", "mean"),
            orders=("customer_key", "size")
        )
    )

    delivery["on_time"] *= 100

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=delivery["hour_band"],
            y=delivery["promised"],

            name="Promised time",

            marker_color=COLORS["neutral"],

            text=delivery["promised"].map(
                lambda value: f"{value:.1f} min"
            ),

            textposition="outside",

            hovertemplate=(
                "Promised: %{y:.2f} minutes"
                "<extra></extra>"
            )
        )
    )

    fig.add_trace(
        go.Bar(
            x=delivery["hour_band"],
            y=delivery["actual"],

            name="Actual time",

            marker_color=COLORS["olive"],

            text=delivery["actual"].map(
                lambda value: f"{value:.2f} min"
            ),

            textposition="outside",

            customdata=delivery[
                ["on_time", "orders"]
            ].to_numpy(),

            hovertemplate=(
                "Actual: %{y:.2f} minutes<br>"
                "On-time: %{customdata[0]:.2f}%<br>"
                "Orders: %{customdata[1]:,.0f}"
                "<extra></extra>"
            )
        )
    )

    fig = apply_chart_theme(fig)

    max_minutes = max(
        delivery["promised"].max(),
        delivery["actual"].max()
    )

    fig.update_layout(
        barmode="group",
        bargap=0.35,
        bargroupgap=0.12
    )

    fig.update_yaxes(
        range=[0, max_minutes * 1.25],
        ticksuffix=" min"
    )

    return fig