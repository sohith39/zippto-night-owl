"""Commercial implications of the free-delivery experiment."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components.charts import apply_chart_theme
from components.metrics import format_currency

from utils.experiment_loader import (
    load_experiment_reports,
    report_to_series
)

from utils.theme import COLORS


CHART_CONFIG = {
    "displayModeBar": False,
    "responsive": True
}


# ---------------------------------------------------------
# Commercial impact calculations
# ---------------------------------------------------------

def calculate_commercial_impact(reports: dict) -> dict:
    """Calculate the incremental economics of the fee waiver."""

    population = reports["population"].set_index(
        "experiment_group"
    )

    control = population.loc["control"]

    treatment = population.loc["free_delivery"]

    control_users = control["assigned_customers"]

    treatment_users = treatment["assigned_customers"]

    # Compare outcomes per assigned customer to account
    # for the unequal randomised group sizes.
    control_frequency = (
        control["night_orders"] / control_users
    )

    treatment_frequency = (
        treatment["night_orders"] / treatment_users
    )

    incremental_orders = (
        treatment_frequency - control_frequency
    ) * treatment_users

    control_cm = (
        control["night_variable_cm"] / control_users
    )

    treatment_cm = (
        treatment["night_variable_cm"] / treatment_users
    )

    incremental_cm = (
        treatment_cm - control_cm
    ) * treatment_users

    cm_per_incremental_order = (
        incremental_cm / incremental_orders
        if incremental_orders > 0
        else None
    )

    return {
        "incremental_orders": incremental_orders,

        "incremental_cm": incremental_cm,

        "cm_per_incremental_order": (
            cm_per_incremental_order
        ),

        "control_cm": control_cm,

        "treatment_cm": treatment_cm
    }


# ---------------------------------------------------------
# Contribution bridge
# ---------------------------------------------------------

def financial_bridge_chart(reports: dict):
    """Explain the change in contribution per assigned user."""

    bridge = report_to_series(
        reports["bridge"]
    )

    impact = calculate_commercial_impact(reports)

    control_cm = impact["control_cm"]

    treatment_cm = impact["treatment_cm"]

    merchandise_effect = float(
        bridge[
            "Change in contribution excluding delivery fees"
        ]
    )

    fee_effect = float(
        bridge["Change in delivery fee revenue"]
    )

    labels = [
        "Control<br>CM",
        "Non-fee<br>contribution",
        "Lost delivery<br>fees",
        "Free delivery<br>CM"
    ]

    values = [
        control_cm,
        merchandise_effect,
        fee_effect,
        0
    ]

    display_values = [
        control_cm,
        merchandise_effect,
        fee_effect,
        treatment_cm
    ]

    text_labels = [
        format_currency(value)
        for value in display_values
    ]

    fig = go.Figure(
        go.Waterfall(
            orientation="v",

            measure=[
                "absolute",
                "relative",
                "relative",
                "total"
            ],

            x=labels,
            y=values,

            text=text_labels,
            textposition="outside",

            textfont=dict(
                size=13,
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

            customdata=text_labels,

            hovertemplate=(
                "<b>%{x}</b><br>"
                "%{customdata} per assigned customer"
                "<extra></extra>"
            ),

            cliponaxis=False
        )
    )

    fig = apply_chart_theme(fig, height=350)

    maximum = max(
        control_cm,
        control_cm + merchandise_effect,
        treatment_cm
    )

    fig.update_layout(
        showlegend=False,
        waterfallgap=0.35,
        hovermode="closest"
    )

    fig.update_yaxes(
        title_text="Variable contribution per user",
        tickprefix="₹",
        range=[0, maximum * 1.25]
    )

    return fig


# ---------------------------------------------------------
# Pricing policy scenarios
# ---------------------------------------------------------

def pricing_scenario_chart(
    pricing: pd.DataFrame
):
    """Compare total contribution under alternative fee policies."""

    data = pricing.copy()

    # Sort by financial performance.
    data = data.sort_values("Total CM")

    colours = [
        COLORS["orange"]
        if "observed" in scenario.lower()
        else COLORS["negative"]
        if margin < 0
        else COLORS["positive"]

        for scenario, margin in zip(
            data["Scenario"],
            data["Total CM"]
        )
    ]

    formatted_values = [
        format_currency(value)
        for value in data["Total CM"]
    ]

    fig = go.Figure(
        go.Bar(
            x=data["Total CM"],

            y=data["Scenario"],

            orientation="h",

            marker_color=colours,

            text=formatted_values,
            textposition="outside",

            textfont=dict(
                size=12,
                color=COLORS["text"]
            ),

            customdata=data[
                [
                    "Estimated night orders",
                    "CM per order"
                ]
            ].to_numpy(),

            hovertemplate=(
                "<b>%{y}</b><br>"
                "Total CM: ₹%{x:,.2f}<br>"
                "Estimated orders: %{customdata[0]:,.0f}<br>"
                "CM per order: ₹%{customdata[1]:,.2f}"
                "<extra></extra>"
            ),

            cliponaxis=False
        )
    )

    fig = apply_chart_theme(fig, height=350)

    minimum = min(data["Total CM"].min(), 0)

    maximum = max(data["Total CM"].max(), 0)

    padding = max(
        (maximum - minimum) * 0.30,
        1
    )

    fig.update_layout(
        showlegend=False,
        bargap=0.42,
        hovermode="closest"
    )

    fig.update_xaxes(
        range=[
            minimum - padding,
            maximum + padding
        ],

        tickprefix="₹",
        tickformat="~s",

        showgrid=True,
        gridcolor=COLORS["grid"],

        zeroline=True,
        zerolinecolor=COLORS["neutral"]
    )

    fig.update_yaxes(
        showgrid=False
    )

    return fig


# ---------------------------------------------------------
# Commercial dashboard
# ---------------------------------------------------------

def render_experiment_commercial():
    """Present incremental economics and pricing decisions."""

    try:

        reports = load_experiment_reports()

    except FileNotFoundError as error:

        st.error(str(error))
        return

    impact = calculate_commercial_impact(
        reports
    )

    pricing = reports["pricing"].copy()

    bridge = report_to_series(
        reports["bridge"]
    )

    st.divider()

    st.markdown(
        """
        <div class="page-eyebrow">
            Commercial evaluation
        </div>
        """,
        unsafe_allow_html=True
    )

    st.header("The cost of incremental demand")

    st.caption(
        "Estimated financial impact across customers "
        "assigned to free night delivery"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Incremental night orders",

            f"{impact['incremental_orders']:,.0f}",

            help=(
                "Estimated additional orders relative to "
                "the control group's ordering frequency."
            )
        )

    with col2:

        st.metric(
            "Night contribution impact",

            format_currency(
                impact["incremental_cm"]
            ),

            help=(
                "Estimated change in night variable "
                "contribution across treatment customers."
            )
        )

    with col3:

        incremental_cost = impact[
            "cm_per_incremental_order"
        ]

        st.metric(
            "CM per incremental order",

            format_currency(incremental_cost)
            if incremental_cost is not None
            else "N/A",

            help=(
                "Total estimated contribution change divided "
                "by estimated incremental orders. This includes "
                "fee revenue lost on existing demand."
            )
        )

    left, right = st.columns(
        2,
        gap="medium"
    )

    with left:

        with st.container(border=True):

            st.subheader("Contribution bridge")

            st.caption(
                "Night variable contribution per assigned customer"
            )

            st.plotly_chart(
                financial_bridge_chart(reports),

                use_container_width=True,

                config=CHART_CONFIG,

                key="experiment_financial_bridge"
            )

    with right:

        with st.container(border=True):

            st.subheader("Pricing policy comparison")

            st.caption(
                "Estimated eight-week contribution "
                "including fixed operating costs"
            )

            st.plotly_chart(
                pricing_scenario_chart(pricing),

                use_container_width=True,

                config=CHART_CONFIG,

                key="experiment_pricing_scenarios"
            )

    non_fee_gain = float(
        bridge[
            "Change in contribution excluding delivery fees"
        ]
    )

    fee_loss = abs(
        float(
            bridge["Change in delivery fee revenue"]
        )
    )

    recovery = (
        non_fee_gain / fee_loss * 100
        if fee_loss > 0
        else 0
    )

    # Commercial interpretation of the contribution bridge.
    _ = st.html(
        f"""
        <div style="
            background-color: {COLORS['orange_light']};
            border-left: 4px solid {COLORS['orange_dark']};
            border-radius: 12px;
            padding: 18px 24px;
            margin: 8px 0 12px 0;
        ">

            <div style="
                color: {COLORS['orange_dark']};
                font-size: 0.72rem;
                font-weight: 700;
                letter-spacing: 0.13em;
                margin-bottom: 6px;
            ">
                SUBSIDY ECONOMICS
            </div>

            <div style="
                color: {COLORS['text']};
                font-size: 1.05rem;
                font-weight: 650;
                margin-bottom: 5px;
            ">
                Additional purchasing failed to recover
                the waived delivery fees
            </div>

            <div style="
                color: {COLORS['text']};
                font-size: 0.90rem;
                line-height: 1.6;
            ">
                The fee waiver reduced delivery revenue by
                ₹{fee_loss:.2f} per assigned customer.
                Additional contribution excluding delivery fees
                recovered ₹{non_fee_gain:.2f}, equivalent to
                {recovery:.2f}% of the forgone fee revenue.
            </div>

        </div>
        """
    )

    # -----------------------------------------------------
    # Detailed pricing comparison
    # -----------------------------------------------------

    with st.expander("Explore pricing scenario calculations"):

        display_pricing = pricing.copy()

        display_pricing["Estimated night orders"] = (
            display_pricing["Estimated night orders"]
            .round(0)
            .astype(int)
        )

        for column in [
            "Variable contribution",
            "Fixed expenses",
            "Total CM",
            "CM per order"
        ]:

            display_pricing[column] = (
                display_pricing[column]
                .map(format_currency)
            )

        st.dataframe(
            display_pricing,

            hide_index=True,

            use_container_width=True
        )

        st.caption(
            "Counterfactual scenarios extrapolate observed "
            "experiment-group economics across the full "
            "assigned population while holding the operating "
            "footprint constant."
        )

        st.caption(
            "These scenarios assume comparable customer response "
            "under full rollout and exclude capacity constraints "
            "or additional operational changes."
        )

        st.download_button(
            label="Download pricing scenarios",

            data=pricing.round(4).to_csv(
                index=False
            ).encode("utf-8-sig"),

            file_name="zippto_pricing_scenarios.csv",

            mime="text/csv",

            key="experiment_pricing_download"
        )

    # -----------------------------------------------------
    # Commercial recommendation
    # -----------------------------------------------------

    standard_fees = pricing.loc[
        pricing["Scenario"].str.contains(
            "standard",
            case=False,
            na=False
        )
    ].iloc[0]

    observed = pricing.loc[
        pricing["Scenario"].str.contains(
            "observed",
            case=False,
            na=False
        )
    ].iloc[0]

    expected_improvement = (
        standard_fees["Total CM"]
        - observed["Total CM"]
    )

    st.divider()

    st.markdown(
        """
        <div class="page-eyebrow">
            Management recommendation
        </div>
        """,
        unsafe_allow_html=True
    )

    st.header("Should Zippto extend free night delivery?")

    _ = st.html(
        f"""
        <div style="
            background-color: {COLORS['olive_light']};
            border-left: 4px solid {COLORS['olive_dark']};
            border-radius: 12px;
            padding: 22px 26px;
            margin: 8px 0 12px 0;
        ">

            <div style="
                color: {COLORS['olive_dark']};
                font-size: 1.2rem;
                font-weight: 700;
                margin-bottom: 10px;
            ">
                Discontinue the blanket fee waiver
            </div>

            <div style="
                color: {COLORS['text']};
                font-size: 0.95rem;
                line-height: 1.7;
            ">
                Restoring standard delivery fees is estimated
                to improve eight-week night contribution by
                <strong>
                    {format_currency(expected_improvement)}
                </strong>
                under the observed experiment economics.
                The remaining estimated contribution of
                <strong>
                    {format_currency(standard_fees['Total CM'])}
                </strong>
                indicates that pricing changes alone are
                insufficient to achieve operating break-even.
            </div>

        </div>
        """
    )

    st.markdown(
        """
        - Restore standard night delivery fees through
          a monitored rollout.

        - Test targeted incentives separately using
          incremental contribution as the success metric.

        - Evaluate store-level operating efficiency and
          demand concentration before expanding coverage.

        - Monitor customer retention following fee restoration.
        """
    )

    with st.expander("Experiment methodology and limitations"):

        st.markdown(
            """
            **Experimental design**

            Customers were randomly assigned to standard
            night delivery fees or free night delivery.

            **Unit of analysis**

            Individual assigned customer.

            **Analysis framework**

            Intention-to-treat. Customers without delivered
            orders retain zero purchasing outcomes.

            **Frequency and contribution**

            Customer-level mean comparisons using Welch's
            independent-samples t-test.

            **Conversion**

            Two-sample proportions comparison.

            **Average order value**

            Customer-level bootstrap resampling preserves
            dependence between orders from the same customer.

            **Multiple comparisons**

            Holm-adjusted significance tests are reported
            alongside individual 95% confidence intervals.

            **Novelty assessment**

            Changes in weekly purchasing frequency are
            compared between the first and final four weeks
            using customer-level observations.

            **Commercial impact**

            Incremental variable contribution excludes
            shared fixed operating costs. Pricing scenarios
            include the complete eight-week operating cost.

            **Limitations**

            The experiment measures the effect of waiving
            delivery fees. It cannot independently identify
            the causal effect of introducing night delivery.

            Customer behaviour after removal of the incentive
            is unobserved.

            Full-rollout estimates assume the observed group
            behaviour remains representative at scale.
            """
        )