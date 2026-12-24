"""Interactive night delivery financial sensitivity analysis."""

import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components.charts import apply_chart_theme
from components.metrics import format_currency
from components.store_analysis import filter_store_nights

from utils.data_loader import load_store_nights
from utils.theme import COLORS


# ---------------------------------------------------------
# Simulator controls
# ---------------------------------------------------------

def reset_scenario():
    """Restore observed operating conditions."""

    st.session_state["sim_demand"] = 0
    st.session_state["sim_fee"] = 0
    st.session_state["sim_rider"] = 0
    st.session_state["sim_store"] = 0


# ---------------------------------------------------------
# Baseline operating economics
# ---------------------------------------------------------

def calculate_baseline(
    store_nights: pd.DataFrame
) -> dict:
    """Calculate observed economics for selected store-nights."""

    orders = float(store_nights["night_orders"].sum())

    if orders <= 0:
        raise ValueError(
            "The selected population has no delivered night orders."
        )

    variable_cm = float(
        store_nights["variable_contribution"].sum()
    )

    fixed_cost = float(
        store_nights["fixed_store_cost"].sum()
    )

    rider_cost = float(
        store_nights["rider_cost"].sum()
    )

    delivery_fees = float(
        store_nights["delivery_fees"].sum()
    )

    total_cm = float(
        store_nights["contribution_margin"].sum()
    )

    return {
        "orders": orders,

        "store_nights": len(store_nights),

        "variable_cm": variable_cm,

        "variable_cm_per_order": variable_cm / orders,

        "fixed_cost": fixed_cost,

        "rider_cost_per_order": rider_cost / orders,

        "delivery_fee_per_order": delivery_fees / orders,

        "total_cm": total_cm,

        "cm_per_order": total_cm / orders,

        "cost_recovery_pct": (
            variable_cm / fixed_cost * 100
            if fixed_cost > 0
            else None
        )
    }


# ---------------------------------------------------------
# Scenario calculations
# ---------------------------------------------------------

def calculate_scenario(
    baseline: dict,
    demand_change: float,
    fee_change: float,
    rider_reduction: float,
    store_reduction: float
) -> dict:
    """Estimate financial performance under revised assumptions."""

    # Demand scales the number of delivered orders.
    projected_orders = (
        baseline["orders"]
        * (1 + demand_change / 100)
    )

    # Average realised delivery fees cannot fall below zero.
    projected_fee = max(
        baseline["delivery_fee_per_order"] + fee_change,
        0
    )

    actual_fee_change = (
        projected_fee
        - baseline["delivery_fee_per_order"]
    )

    rider_saving = (
        baseline["rider_cost_per_order"]
        * rider_reduction / 100
    )

    # Merchandise margin and packaging cost per order
    # remain constant within the scenario.
    projected_variable_per_order = (
        baseline["variable_cm_per_order"]
        + actual_fee_change
        + rider_saving
    )

    projected_variable_cm = (
        projected_orders
        * projected_variable_per_order
    )

    # Fixed costs change independently of order volume.
    projected_fixed_cost = (
        baseline["fixed_cost"]
        * (1 - store_reduction / 100)
    )

    projected_total_cm = (
        projected_variable_cm
        - projected_fixed_cost
    )

    projected_cm_per_order = (
        projected_total_cm / projected_orders
        if projected_orders > 0
        else None
    )

    improvement = (
        projected_total_cm
        - baseline["total_cm"]
    )

    # Break-even is only finite with positive unit contribution.
    if projected_variable_per_order > 0:

        breakeven_orders = (
            projected_fixed_cost
            / projected_variable_per_order
        )

        additional_orders = max(
            breakeven_orders - projected_orders,
            0
        )

        remaining_growth = (
            additional_orders
            / projected_orders * 100
            if projected_orders > 0
            else None
        )

    else:

        breakeven_orders = None
        additional_orders = None
        remaining_growth = None

    return {
        "orders": projected_orders,

        "delivery_fee_per_order": projected_fee,

        "variable_cm_per_order": (
            projected_variable_per_order
        ),

        "variable_cm": projected_variable_cm,

        "fixed_cost": projected_fixed_cost,

        "total_cm": projected_total_cm,

        "cm_per_order": projected_cm_per_order,

        "improvement": improvement,

        "cost_recovery_pct": (
            projected_variable_cm
            / projected_fixed_cost * 100
            if projected_fixed_cost > 0
            else None
        ),

        "breakeven_orders": breakeven_orders,

        "additional_orders": additional_orders,

        "remaining_growth_pct": remaining_growth,

        "rider_saving_per_order": rider_saving
    }


# ---------------------------------------------------------
# Scenario comparison chart
# ---------------------------------------------------------

def scenario_comparison_chart(
    baseline: dict,
    scenario: dict
):
    """Compare observed and simulated contribution margins."""

    labels = ["Observed", "Projected"]

    values = [
        baseline["total_cm"],
        scenario["total_cm"]
    ]

    colours = [
        COLORS["positive"]
        if value >= 0
        else COLORS["negative"]
        for value in values
    ]

    formatted_values = [
        format_currency(value)
        for value in values
    ]

    fig = go.Figure(
        go.Bar(
            x=labels,
            y=values,

            marker_color=colours,

            text=formatted_values,
            textposition="outside",

            textfont=dict(
                size=14,
                color=COLORS["text"]
            ),

            customdata=formatted_values,

            hovertemplate=(
                "<b>%{x}</b><br>"
                "Contribution: %{customdata}"
                "<extra></extra>"
            ),

            width=0.48,

            cliponaxis=False
        )
    )

    fig = apply_chart_theme(fig, height=310)

    lower = min(min(values), 0)
    upper = max(max(values), 0)

    padding = max(
        (upper - lower) * 0.28,
        1
    )

    fig.update_yaxes(
        range=[lower - padding, upper + padding],
        tickprefix="₹",
        tickformat="~s",
        zeroline=True,
        zerolinecolor=COLORS["neutral"],
        zerolinewidth=1.5
    )

    fig.update_layout(
        showlegend=False,
        hovermode="closest"
    )

    return fig


# ---------------------------------------------------------
# Scenario interpretation
# ---------------------------------------------------------

def render_scenario_insight(
    baseline: dict,
    scenario: dict
):
    """Explain the commercial outcome of the scenario."""

    total_cm = scenario["total_cm"]

    improvement = scenario["improvement"]

    if abs(total_cm) < 0.005:

        headline = "The scenario reaches break-even"

        description = (
            "Projected variable contribution covers "
            "the revised store operating costs."
        )

        accent = COLORS["olive_dark"]
        background = COLORS["olive_light"]

    elif total_cm > 0:

        headline = "The scenario is contribution-positive"

        description = (
            f"Projected contribution reaches "
            f"{format_currency(total_cm)}, equivalent to "
            f"{format_currency(scenario['cm_per_order'])} "
            f"per order."
        )

        accent = COLORS["positive"]
        background = COLORS["olive_light"]

    elif scenario["remaining_growth_pct"] is None:

        headline = "Demand growth alone cannot restore profitability"

        description = (
            "Projected variable contribution per order "
            "is non-positive. Unit economics must improve "
            "before additional demand can recover fixed costs."
        )

        accent = COLORS["negative"]
        background = COLORS["negative_light"]

    else:

        headline = "The scenario remains below break-even"

        extra_orders = math.ceil(
            scenario["additional_orders"]
        )

        extra_per_night = (
            scenario["additional_orders"]
            / baseline["store_nights"]
        )

        description = (
            f"Projected contribution remains negative at "
            f"{format_currency(total_cm)}. A further "
            f"{scenario['remaining_growth_pct']:.2f}% "
            f"increase in demand, approximately "
            f"{extra_orders:,} additional orders or "
            f"{extra_per_night:.2f} per store-night, "
            f"would be required to break even."
        )

        accent = COLORS["orange_dark"]
        background = COLORS["orange_light"]

    if improvement > 0.005:

        comparison = (
            f"Improvement over baseline: "
            f"{format_currency(improvement)}"
        )

    elif improvement < -0.005:

        comparison = (
            f"Additional loss or reduction in contribution: "
            f"{format_currency(abs(improvement))}"
        )

    else:

        comparison = "No material change from observed performance."

    _ = st.html(
        f"""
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
                SCENARIO OUTCOME
            </div>

            <div style="
                color: {COLORS['text']};
                font-size: 1.05rem;
                font-weight: 650;
                margin-bottom: 5px;
            ">
                {headline}
            </div>

            <div style="
                color: {COLORS['text']};
                font-size: 0.90rem;
                line-height: 1.6;
            ">
                {description}
            </div>

            <div style="
                color: {accent};
                font-size: 0.86rem;
                font-weight: 600;
                margin-top: 8px;
            ">
                {comparison}
            </div>

        </div>
        """
    )


# ---------------------------------------------------------
# Simulator interface
# ---------------------------------------------------------

def render_simulator():
    """Render the interactive night delivery sensitivity model."""

    selected_band = st.session_state.get(
        "filter_band", "All"
    )

    if selected_band == "Day":
        return

    try:

        store_nights = load_store_nights()

    except FileNotFoundError as error:

        st.error(str(error))
        return

    selected_nights = filter_store_nights(
        store_nights
    )

    if (
        selected_nights.empty
        or selected_nights["night_orders"].sum() <= 0
    ):
        return

    baseline = calculate_baseline(selected_nights)

    st.divider()

    st.markdown(
        """
        <div class="page-eyebrow">
            Decision support
        </div>
        """,
        unsafe_allow_html=True
    )

    st.header("Night delivery simulator")

    st.caption(
        "Explore how demand, delivery pricing and operating "
        "costs could change night delivery profitability."
    )

    st.caption(
        f"{selected_nights['store_id'].nunique()} stores · "
        f"{len(selected_nights):,} store-nights · "
        f"{baseline['orders']:,.0f} observed orders"
    )

    if st.session_state.get("filter_group", "All") != "All":

        st.info(
            "The simulator uses the complete customer "
            "population for the selected stores and weeks. "
            "Experiment-group filtering is excluded."
        )

    controls, chart = st.columns(
        [1, 1.15],
        gap="medium"
    )

    with controls:

        with st.container(border=True):

            st.subheader("Scenario assumptions")

            demand_change = st.slider(
                "Demand change",
                min_value=-30,
                max_value=150,
                value=0,
                step=1,
                format="%d%%",
                key="sim_demand",
                help=(
                    "Assumed change in delivered night orders "
                    "relative to the selected baseline."
                )
            )

            fee_change = st.slider(
                "Average delivery fee change",
                min_value=-10,
                max_value=25,
                value=0,
                step=1,
                format="₹%d",
                key="sim_fee",
                help=(
                    "Change in realised delivery fee per order. "
                    "Adjust demand separately to represent "
                    "possible customer response."
                )
            )

            rider_reduction = st.slider(
                "Rider cost reduction",
                min_value=0,
                max_value=30,
                value=0,
                step=1,
                format="%d%%",
                key="sim_rider",
                help=(
                    "Assumed percentage reduction in average "
                    "rider cost per delivered order."
                )
            )

            store_reduction = st.slider(
                "Store operating cost reduction",
                min_value=0,
                max_value=50,
                value=0,
                step=1,
                format="%d%%",
                key="sim_store",
                help=(
                    "Assumed reduction in total fixed "
                    "night operating expenses."
                )
            )

            st.button(
                "Reset scenario",
                on_click=reset_scenario,
                use_container_width=True,
                key="reset_financial_scenario"
            )

    scenario = calculate_scenario(
        baseline=baseline,
        demand_change=demand_change,
        fee_change=fee_change,
        rider_reduction=rider_reduction,
        store_reduction=store_reduction
    )

    with chart:

        with st.container(border=True):

            st.subheader("Contribution comparison")

            st.caption(
                "Observed versus projected contribution margin"
            )

            st.plotly_chart(
                scenario_comparison_chart(
                    baseline,
                    scenario
                ),

                use_container_width=True,

                config={
                    "displayModeBar": False,
                    "responsive": True
                },

                key="financial_scenario_comparison"
            )

    # Projected financial indicators
    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Projected orders",
            f"{scenario['orders']:,.0f}"
        )

    with col2:

        st.metric(
            "Projected contribution",
            format_currency(scenario["total_cm"])
        )

    with col3:

        st.metric(
            "Projected CM/order",
            format_currency(scenario["cm_per_order"])
        )

    with col4:

        recovery = scenario["cost_recovery_pct"]

        st.metric(
            "Fixed-cost recovery",
            f"{recovery:.2f}%"
            if recovery is not None
            else "N/A"
        )

    render_scenario_insight(
        baseline,
        scenario
    )

    # Detailed financial comparison for verification
    with st.expander("Compare scenario calculations"):

        comparison = pd.DataFrame({
            "Metric": [
                "Delivered orders",
                "Delivery fee per order (₹)",
                "Variable CM per order (₹)",
                "Variable contribution (₹)",
                "Fixed operating costs (₹)",
                "Contribution margin (₹)",
                "Contribution per order (₹)",
                "Fixed-cost recovery (%)"
            ],

            "Observed": [
                baseline["orders"],
                baseline["delivery_fee_per_order"],
                baseline["variable_cm_per_order"],
                baseline["variable_cm"],
                baseline["fixed_cost"],
                baseline["total_cm"],
                baseline["cm_per_order"],
                baseline["cost_recovery_pct"]
            ],

            "Projected": [
                scenario["orders"],
                scenario["delivery_fee_per_order"],
                scenario["variable_cm_per_order"],
                scenario["variable_cm"],
                scenario["fixed_cost"],
                scenario["total_cm"],
                scenario["cm_per_order"],
                scenario["cost_recovery_pct"]
            ]
        })

        comparison["Change"] = (
            comparison["Projected"]
            - comparison["Observed"]
        )

        st.dataframe(
            comparison.round(2),
            hide_index=True,
            use_container_width=True
        )

        export = comparison.copy()

        export["Demand change (%)"] = demand_change

        export["Fee change (₹)"] = fee_change

        export["Rider reduction (%)"] = rider_reduction

        export["Store reduction (%)"] = store_reduction

        export["Cities"] = ", ".join(
            sorted(selected_nights["city"].unique())
        )

        export["Stores"] = ", ".join(
            sorted(selected_nights["store_id"].unique())
        )

        export["Weeks"] = ", ".join(
            str(week)
            for week in sorted(
                selected_nights["launch_week"].unique()
            )
        )

        st.download_button(
            label="Download scenario comparison",

            data=export.round(2).to_csv(
                index=False
            ).encode("utf-8-sig"),

            file_name="zippto_financial_scenario.csv",

            mime="text/csv",

            key="download_financial_scenario"
        )

    with st.expander("Model assumptions and limitations"):

        st.markdown(
            """
            **Demand**

            Order volume changes uniformly across the selected
            operating population.

            **Pricing**

            Delivery fee changes represent changes in average
            realised fee revenue per order.

            **Variable costs**

            Merchandise margin and packaging cost per order
            remain constant.

            **Fixed costs**

            Store operating costs remain independent of demand
            unless explicitly adjusted.

            **Capacity**

            The model assumes sufficient rider and store capacity
            to fulfil projected demand.

            **Customer response**

            Price elasticity, retention effects and service
            quality changes are not automatically estimated.

            **Interpretation**

            The simulator provides conditional financial
            scenarios. These projections should be evaluated
            alongside the randomised experiment findings.
            """
        )