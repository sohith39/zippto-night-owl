"""Store-level profitability and break-even analysis."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components.charts import apply_chart_theme
from utils.data_loader import load_store_nights
from utils.theme import COLORS


CHART_CONFIG = {
    "displayModeBar": False,
    "responsive": True
}


# ---------------------------------------------------------
# Filter the complete operating calendar
# ---------------------------------------------------------

def filter_store_nights(
    store_nights: pd.DataFrame
) -> pd.DataFrame:
    """Apply geographical and temporal operating filters."""

    selected_cities = st.session_state.get(
        "filter_city", []
    )

    selected_weeks = st.session_state.get(
        "filter_week", []
    )

    selected_stores = st.session_state.get(
        "filter_store", []
    )

    mask = pd.Series(True, index=store_nights.index)

    if selected_cities:

        mask &= store_nights["city"].isin(
            selected_cities
        )

    if selected_weeks:

        mask &= store_nights["launch_week"].isin(
            selected_weeks
        )

    if selected_stores:

        mask &= store_nights["store_id"].isin(
            selected_stores
        )

    # Experiment assignment does not change the operating
    # cost of keeping an entire store open.
    return store_nights.loc[mask].copy()


# ---------------------------------------------------------
# City-hour profitability heatmap
# ---------------------------------------------------------

def profitability_heatmap(
    orders: pd.DataFrame
):
    """Compare allocated night contribution per order."""

    night_orders = orders.loc[
        orders["hour_band"] == "Night"
    ]

    hourly_margin = night_orders.pivot_table(
        index="city",
        columns="order_hour",
        values="contribution_margin",
        aggfunc="mean",
        observed=True
    )

    hourly_margin = hourly_margin.reindex(
        columns=[0, 1, 2, 3]
    )

    # Rank cities using weighted contribution per order.
    city_order = (
        night_orders.groupby("city")["contribution_margin"]
        .mean()
        .sort_values(ascending=False)
        .index
    )

    hourly_margin = hourly_margin.reindex(city_order)

    values = hourly_margin.to_numpy(dtype=float)

    # Keep zero at the centre of the colour scale.
    limit = max(
        float(np.nanmax(np.abs(values))),
        1
    )

    hour_labels = [
        "12–1 AM",
        "1–2 AM",
        "2–3 AM",
        "3–4 AM"
    ]

    fig = go.Figure(
        go.Heatmap(
            z=values,

            x=hour_labels,
            y=hourly_margin.index.tolist(),

            zmin=-limit,
            zmax=limit,

            colorscale=[
                [0.00, "#B44343"],
                [0.25, "#E6A49A"],
                [0.50, "#FAF9F6"],
                [0.75, "#A7BD91"],
                [1.00, "#42734C"]
            ],

            xgap=5,
            ygap=5,

            colorbar=dict(
                title="₹ / order",
                thickness=12,
                len=0.85
            ),

            hoverongaps=False,

            hovertemplate=(
                "<b>%{y}</b><br>"
                "%{x}<br>"
                "CM/order: ₹%{z:.2f}"
                "<extra></extra>"
            )
        )
    )

    # Add contrasting labels for readability.
    for row, city in enumerate(hourly_margin.index):

        for column, hour in enumerate(hour_labels):

            value = values[row, column]

            if pd.isna(value):
                continue

            label = (
                f"₹{value:,.2f}"
                if value >= 0
                else f"−₹{abs(value):,.2f}"
            )

            text_color = (
                "#FFFFFF"
                if abs(value) / limit > 0.75
                else COLORS["text"]
            )

            fig.add_annotation(
                x=hour,
                y=city,
                text=label,
                showarrow=False,
                font=dict(
                    size=13,
                    color=text_color
                )
            )

    fig = apply_chart_theme(fig, height=345)

    fig.update_layout(
        hovermode="closest",
        margin=dict(
            l=15,
            r=35,
            t=20,
            b=15
        )
    )

    fig.update_yaxes(
        autorange="reversed",
        showgrid=False
    )

    fig.update_xaxes(
        showgrid=False,
        side="bottom"
    )

    return fig


# ---------------------------------------------------------
# Break-even calculations
# ---------------------------------------------------------

def calculate_breakeven(
    store_nights: pd.DataFrame
) -> pd.DataFrame:
    """Estimate break-even demand at the observed unit margin."""

    summary = (
        store_nights.groupby(
            "city",
            as_index=False
        )
        .agg(
            stores=("store_id", "nunique"),

            store_nights=("operating_date", "size"),

            night_orders=("night_orders", "sum"),

            variable_cm=(
                "variable_contribution", "sum"
            ),

            fixed_cost=("fixed_store_cost", "sum"),

            total_cm=("contribution_margin", "sum")
        )
    )

    # Include zero-order operating nights in the denominator.
    summary["current_demand"] = (
        summary["night_orders"]
        / summary["store_nights"]
    )

    summary["variable_cm_per_order"] = (
        summary["variable_cm"]
        / summary["night_orders"].replace(0, np.nan)
    )

    summary["cost_per_store_night"] = (
        summary["fixed_cost"]
        / summary["store_nights"]
    )

    # Additional demand cannot recover costs when
    # contribution per order is zero or negative.
    positive_margin = summary[
        "variable_cm_per_order"
    ].where(
        summary["variable_cm_per_order"] > 0
    )

    summary["breakeven_demand"] = (
        summary["cost_per_store_night"]
        / positive_margin
    )

    summary["minimum_whole_orders"] = np.ceil(
        summary["breakeven_demand"]
    )

    summary["additional_orders"] = (
        summary["breakeven_demand"]
        - summary["current_demand"]
    ).clip(lower=0)

    summary["required_growth_pct"] = (
        summary["additional_orders"]
        / summary["current_demand"].replace(0, np.nan)
        * 100
    )

    summary["fixed_cost_recovery_pct"] = (
        summary["variable_cm"]
        / summary["fixed_cost"].replace(0, np.nan)
        * 100
    )

    return summary.sort_values(
        "fixed_cost_recovery_pct",
        ascending=False
    )


def breakeven_chart(summary: pd.DataFrame):
    """Compare current demand with break-even demand."""

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=summary["city"],
            y=summary["current_demand"],

            name="Current demand",

            marker_color=COLORS["olive"],

            text=summary["current_demand"].map(
                lambda value: f"{value:.1f}"
            ),

            textposition="outside",

            hovertemplate=(
                "<b>%{x}</b><br>"
                "Current: %{y:.2f} orders"
                "<extra></extra>"
            )
        )
    )

    fig.add_trace(
        go.Bar(
            x=summary["city"],
            y=summary["breakeven_demand"],

            name="Break-even demand",

            marker_color=COLORS["orange"],

            text=summary["breakeven_demand"].map(
                lambda value: (
                    f"{value:.1f}"
                    if pd.notna(value)
                    else ""
                )
            ),

            textposition="outside",

            hovertemplate=(
                "<b>%{x}</b><br>"
                "Break-even: %{y:.2f} orders"
                "<extra></extra>"
            )
        )
    )

    fig = apply_chart_theme(fig, height=345)

    maximum = summary[
        ["current_demand", "breakeven_demand"]
    ].max().max()

    fig.update_layout(
        barmode="group",
        bargap=0.28,
        bargroupgap=0.10
    )

    fig.update_yaxes(
        title_text="Orders per store-night",
        range=[0, max(maximum * 1.25, 1)]
    )

    return fig


# ---------------------------------------------------------
# Store performance
# ---------------------------------------------------------

def calculate_store_performance(
    store_nights: pd.DataFrame
) -> pd.DataFrame:
    """Calculate profitability for individual stores."""

    data = store_nights.copy()

    data["profitable_night"] = (
        data["contribution_margin"] > 0
    )

    performance = (
        data.groupby(
            ["city", "store_id"],
            as_index=False
        )
        .agg(
            operating_nights=("operating_date", "size"),

            orders=("night_orders", "sum"),

            variable_cm=(
                "variable_contribution", "sum"
            ),

            fixed_cost=("fixed_store_cost", "sum"),

            total_cm=("contribution_margin", "sum"),

            profitable_nights=(
                "profitable_night", "sum"
            )
        )
    )

    performance["orders_per_night"] = (
        performance["orders"]
        / performance["operating_nights"]
    )

    performance["cm_per_order"] = (
        performance["total_cm"]
        / performance["orders"].replace(0, np.nan)
    )

    performance["fixed_cost_recovery_pct"] = (
        performance["variable_cm"]
        / performance["fixed_cost"].replace(0, np.nan)
        * 100
    )

    performance["profitable_nights_pct"] = (
        performance["profitable_nights"]
        / performance["operating_nights"]
        * 100
    )

    # Classify using cumulative contribution.
    performance["status"] = np.select(
        [
            performance["total_cm"] > 0,
            performance["total_cm"] < 0
        ],
        [
            "Profitable",
            "Loss-making"
        ],
        default="Break-even"
    )

    return performance.sort_values(
        "total_cm",
        ascending=False
    )


def render_store_table(performance: pd.DataFrame):
    """Display and export the store profitability ranking."""

    display_table = performance[
        [
            "city",
            "store_id",
            "operating_nights",
            "orders",
            "orders_per_night",
            "cm_per_order",
            "total_cm",
            "fixed_cost_recovery_pct",
            "profitable_nights_pct",
            "status"
        ]
    ].copy()

    display_table.columns = [
        "City",
        "Store",
        "Nights",
        "Orders",
        "Orders/night",
        "CM/order",
        "Total CM",
        "Cost recovery",
        "Profitable nights",
        "Status"
    ]

    st.dataframe(
        display_table,

        hide_index=True,
        use_container_width=True,

        column_config={

            "Orders/night": st.column_config.NumberColumn(
                format="%.2f"
            ),

            "CM/order": st.column_config.NumberColumn(
                format="₹%.2f"
            ),

            "Total CM": st.column_config.NumberColumn(
                format="₹%.2f"
            ),

            "Cost recovery": st.column_config.NumberColumn(
                format="%.2f%%"
            ),

            "Profitable nights": st.column_config.NumberColumn(
                format="%.2f%%"
            )
        }
    )

    st.download_button(
        label="Download store performance",

        data=display_table.round(2).to_csv(
            index=False
        ).encode("utf-8-sig"),

        file_name="zippto_store_performance.csv",

        mime="text/csv",

        key="store_performance_download"
    )


# ---------------------------------------------------------
# Operational dashboard
# ---------------------------------------------------------

def render_store_analysis(orders: pd.DataFrame):
    """Render night profitability and operating performance."""

    selected_band = st.session_state.get(
        "filter_band", "All"
    )

    if selected_band == "Day":

        st.info(
            "Select Night or All to explore night store "
            "operating costs and break-even demand."
        )

        return

    try:

        store_nights = load_store_nights()

    except FileNotFoundError as error:

        st.error(str(error))
        return

    selected_nights = filter_store_nights(store_nights)

    if selected_nights.empty:

        st.info(
            "No night-enabled stores match this selection."
        )

        return

    night_orders = orders.loc[
        orders["hour_band"] == "Night"
    ]

    st.divider()

    st.markdown(
        """
        <div class="page-eyebrow">
            Operating efficiency
        </div>
        """,
        unsafe_allow_html=True
    )

    st.header("Night store performance")

    st.caption(
        "Evaluate demand concentration, fixed-cost recovery "
        "and the operating viability of night delivery."
    )

    experiment_group = st.session_state.get(
        "filter_group", "All"
    )

    if experiment_group != "All":

        st.info(
            "The hourly heatmap reflects the selected "
            "experiment group. Break-even and store performance "
            "use all customers within the selected stores and "
            "weeks because operating costs are shared."
        )

    breakeven = calculate_breakeven(selected_nights)

    performance = calculate_store_performance(
        selected_nights
    )

    # Operating portfolio summary
    total_stores = len(performance)

    profitable_stores = int(
        performance["total_cm"].gt(0).sum()
    )

    profitable_nights = int(
        selected_nights["contribution_margin"].gt(0).sum()
    )

    recovery = (
        selected_nights["variable_contribution"].sum()
        / selected_nights["fixed_store_cost"].sum()
        * 100
    )

    avg_demand = (
        selected_nights["night_orders"].sum()
        / len(selected_nights)
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Profitable stores",
            f"{profitable_stores} / {total_stores}",
            help=(
                "Stores with positive cumulative contribution "
                "during the selected operating period."
            )
        )

    with col2:

        st.metric(
            "Profitable store-nights",
            f"{profitable_nights} / {len(selected_nights)}"
        )

    with col3:

        st.metric(
            "Fixed-cost recovery",
            f"{recovery:.2f}%",
            help=(
                "Variable contribution divided by "
                "night store operating costs."
            )
        )

    with col4:

        st.metric(
            "Orders per store-night",
            f"{avg_demand:.2f}"
        )

    # Hourly profitability and break-even comparison
    left, right = st.columns(2, gap="medium")

    with left:

        with st.container(border=True):

            st.subheader("Hourly profitability")

            st.caption(
                "Night contribution per delivered order"
            )

            if night_orders.empty:

                st.info(
                    "No night orders match the selected filters."
                )

            else:

                st.plotly_chart(
                    profitability_heatmap(night_orders),

                    use_container_width=True,

                    config=CHART_CONFIG,

                    key="night_profitability_heatmap"
                )

    with right:

        with st.container(border=True):

            st.subheader("Break-even demand")

            st.caption(
                "Observed demand versus required orders "
                "per store-night"
            )

            st.plotly_chart(
                breakeven_chart(breakeven),

                use_container_width=True,

                config=CHART_CONFIG,

                key="city_breakeven_chart"
            )

    # Detailed break-even calculations
    with st.expander("Explore break-even calculations"):

        break_table = breakeven[
            [
                "city",
                "current_demand",
                "variable_cm_per_order",
                "breakeven_demand",
                "minimum_whole_orders",
                "additional_orders",
                "required_growth_pct",
                "fixed_cost_recovery_pct"
            ]
        ].copy()

        break_table.columns = [
            "City",
            "Current demand",
            "Variable CM/order (₹)",
            "Break-even demand",
            "Minimum whole orders",
            "Additional orders",
            "Growth required (%)",
            "Cost recovery (%)"
        ]

        st.dataframe(
            break_table.round(2),
            hide_index=True,
            use_container_width=True
        )

        st.markdown(
            """
            **Break-even demand**

            Fixed cost per store-night divided by variable
            contribution per delivered order.

            **Required demand growth**

            Additional orders required divided by current
            average nightly orders.

            **Assumption**

            Variable contribution per order and fixed operating
            costs remain constant as demand changes.
            """
        )

        st.caption(
            "A missing break-even value indicates that the "
            "observed unit contribution is insufficient to "
            "calculate a finite demand threshold."
        )

    # Store-level profitability ranking
    with st.container(border=True):

        st.subheader("Store profitability ranking")

        st.caption(
            "Ranked by cumulative night contribution margin "
            "within the selected geographical and weekly filters."
        )

        render_store_table(performance)

        st.caption(
            "Fixed costs include the complete operating calendar, "
            "including store-nights with zero delivered orders."
        )

    st.caption(
        "Hourly margins reflect allocated costs. Closing an "
        "hour improves profitability only if the avoidable "
        "costs exceed the contribution forgone."
    )