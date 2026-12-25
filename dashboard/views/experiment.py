"""Randomised free-delivery experiment dashboard."""

import pandas as pd
import streamlit as st

from components.metrics import format_currency

from components.experiment_charts import (
    treatment_effect_chart,
    weekly_effect_chart,
    experiment_frequency_chart
)

from utils.experiment_loader import (
    load_experiment_reports,
    report_to_series,
    find_metric
)

from utils.theme import COLORS


CHART_CONFIG = {
    "displayModeBar": False,
    "responsive": True
}


# ---------------------------------------------------------
# Executive experiment summary
# ---------------------------------------------------------

def render_experiment_metrics(reports: dict):
    """Present the primary intention-to-treat outcomes."""

    effects = reports["effects"]

    population = reports["population"]

    frequency = find_metric(
        effects,
        "Orders per assigned"
    )

    conversion = find_metric(
        effects,
        "Conversion"
    )

    contribution = find_metric(
        effects,
        "Variable CM"
    )

    assigned_customers = population[
        "assigned_customers"
    ].sum()

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Assigned customers",

            f"{assigned_customers:,.0f}",

            help=(
                "All randomised customers, including "
                "customers without night orders."
            )
        )

    with col2:

        st.metric(
            "Night frequency lift",

            f"{frequency['Relative lift (%)']:+.2f}%",

            help=(
                "Relative change in night orders per "
                "assigned customer."
            )
        )

    with col3:

        st.metric(
            "Conversion change",

            f"{conversion['Difference']:+.2f} pp",

            help=(
                "Absolute difference in the percentage "
                "of assigned customers placing a night order."
            )
        )

    with col4:

        st.metric(
            "Variable CM change/user",

            format_currency(
                contribution["Difference"]
            ),

            help=(
                "Change in night variable contribution "
                "per assigned customer."
            )
        )

    _ = st.html(
        f"""
        <div style="
            background-color: {COLORS['orange_light']};
            border-left: 4px solid {COLORS['orange']};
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
                EXPERIMENT FINDING
            </div>

            <div style="
                color: {COLORS['text']};
                font-size: 1.05rem;
                font-weight: 650;
                margin-bottom: 5px;
            ">
                Free delivery increased frequency
                at a financial cost
            </div>

            <div style="
                color: {COLORS['text']};
                font-size: 0.90rem;
                line-height: 1.6;
            ">
                Night orders per assigned customer increased by
                {frequency['Relative lift (%)']:.2f}%,
                while variable contribution per customer
                declined by
                {abs(contribution['Relative lift (%)']):.2f}%.
                Conversion and average order value showed
                no statistically significant improvement.
            </div>

        </div>
        """
    )


# ---------------------------------------------------------
# Experiment integrity
# ---------------------------------------------------------

def render_experiment_integrity(reports: dict):
    """Present assignment and treatment compliance checks."""

    population = reports["population"].set_index(
        "experiment_group"
    )

    assignment = reports["assignment"]

    balance = reports["balance"]

    compliance = reports["compliance"]

    srm = report_to_series(
        reports["srm"]
    )

    control = population.loc[
        "control", "assigned_customers"
    ]

    treatment = population.loc[
        "free_delivery", "assigned_customers"
    ]

    unexpected_fees = compliance[
        "unexpected_fee_orders"
    ].sum()

    maximum_smd = balance["Absolute SMD"].max()

    duplicate_assignments = (
        assignment["assignment_records"].sum()
        - assignment["unique_customers"].sum()
    )

    srm_p = float(srm["P-value"])

    with st.expander(
        "Experiment integrity and randomisation checks"
    ):

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Control customers",
                f"{control:,.0f}"
            )

        with col2:

            st.metric(
                "Free-delivery customers",
                f"{treatment:,.0f}"
            )

        with col3:

            st.metric(
                "Sample ratio p-value",
                f"{srm_p:.4f}"
            )

        checks = pd.DataFrame({

            "Validation": [
                "Sample ratio mismatch",
                "Maximum absolute SMD",
                "Within-group duplicate assignments",
                "Unexpected delivery fees"
            ],

            "Observed": [
                f"p = {srm_p:.4f}",
                f"{maximum_smd:.4f}",
                str(int(duplicate_assignments)),
                str(int(unexpected_fees))
            ],

            "Reference": [
                "p ≥ 0.05",
                "Below 0.10",
                "0",
                "0"
            ],

            "Result": [
                "Passed" if srm_p >= 0.05 else "Review",

                "Passed"
                if maximum_smd < 0.10
                else "Review",

                "Passed"
                if duplicate_assignments == 0
                else "Review",

                "Passed"
                if unexpected_fees == 0
                else "Review"
            ]
        })

        st.dataframe(
            checks,
            hide_index=True,
            use_container_width=True
        )

        st.markdown("**Pre-experiment customer balance**")

        st.dataframe(
            balance.round(4),
            hide_index=True,
            use_container_width=True
        )

        st.markdown("**Treatment compliance**")

        st.dataframe(
            compliance,
            hide_index=True,
            use_container_width=True
        )

        st.caption(
            "Baseline balance and assignment checks support "
            "the integrity of the randomisation. They cannot "
            "prove that every unobserved characteristic is balanced."
        )


# ---------------------------------------------------------
# Individual treatment effect exploration
# ---------------------------------------------------------

def render_treatment_effects(reports: dict):
    """Explore uncertainty for each experiment outcome."""

    effects = reports["effects"]

    st.divider()

    st.markdown(
        """
        <div class="page-eyebrow">
            Statistical evidence
        </div>
        """,
        unsafe_allow_html=True
    )

    st.header("Treatment effectiveness")

    st.caption(
        "Treatment minus control with individual "
        "95% confidence intervals"
    )

    metric_options = {

        "Order frequency": {
            "search": "Orders per assigned",
            "unit": "Orders per assigned customer",
            "type": "frequency"
        },

        "Conversion": {
            "search": "Conversion",
            "unit": "Percentage points",
            "type": "percentage"
        },

        "Average order value": {
            "search": "Average order value",
            "unit": "₹ per order",
            "type": "currency"
        },

        "Variable contribution": {
            "search": "Variable CM",
            "unit": "₹ per assigned customer",
            "type": "currency"
        }
    }

    with st.container(border=True):

        selected_metric = st.radio(
            "Select an outcome",

            options=list(metric_options.keys()),

            horizontal=True,

            key="selected_experiment_metric"
        )

        config = metric_options[selected_metric]

        metric = find_metric(
            effects,
            config["search"]
        )

        def format_result(value, difference=False):

            if config["type"] == "currency":

                return format_currency(value)

            if config["type"] == "percentage":

                if difference:
                    return f"{value:+.2f} pp"

                return f"{value:.2f}%"

            if difference:
                return f"{value:+.4f}"

            return f"{value:.4f}"

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "Control",
                format_result(metric["Control"])
            )

        with col2:

            st.metric(
                "Free delivery",
                format_result(metric["Treatment"])
            )

        with col3:

            st.metric(
                "Absolute effect",

                format_result(
                    metric["Difference"],
                    difference=True
                )
            )

        with col4:

            st.metric(
                "Relative lift",

                f"{metric['Relative lift (%)']:+.2f}%"
            )

        st.plotly_chart(
            treatment_effect_chart(
                metric,
                config["unit"]
            ),

            use_container_width=True,

            config=CHART_CONFIG,

            key="experiment_effect_interval"
        )

        lower = metric["CI lower"]

        upper = metric["CI upper"]

        adjusted_p = metric["Adjusted p-value"]

        significant = (
            str(metric["Significant"]).lower() == "yes"
        )

        result = (
            "Statistically significant"
            if significant
            else "Statistically inconclusive"
        )

        st.markdown(
            f"**{result}** · "
            f"95% CI [{lower:+.4f}, {upper:+.4f}] · "
            f"Adjusted p-value {adjusted_p:.4g}"
        )

        st.caption(
            "The point represents the estimated treatment "
            "effect. The horizontal line represents its "
            "95% confidence interval. The dashed vertical "
            "line represents zero effect."
        )

        st.caption(
            "Significance classifications use Holm-adjusted "
            "p-values across the four experiment outcomes."
        )


# ---------------------------------------------------------
# Weekly treatment effectiveness
# ---------------------------------------------------------

def render_novelty_analysis(reports: dict):
    """Evaluate changes in treatment effectiveness over time."""

    weekly = reports["weekly"].sort_values(
        "Week"
    )

    novelty = report_to_series(
        reports["novelty"]
    )

    early_effect = weekly.loc[
        weekly["Week"] <= 4,
        "Absolute effect"
    ].mean()

    late_effect = weekly.loc[
        weekly["Week"] >= 5,
        "Absolute effect"
    ].mean()

    effect_decay = (
        (early_effect - late_effect)
        / early_effect
        * 100
        if early_effect != 0
        else None
    )

    st.divider()

    st.markdown(
        """
        <div class="page-eyebrow">
            Novelty and persistence
        </div>
        """,
        unsafe_allow_html=True
    )

    st.header("Did the promotional effect persist?")

    st.caption(
        "Weekly intention-to-treat effects across "
        "the eight-week experiment"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Weeks 1–4",

            f"{early_effect * 1000:+.2f}",

            help=(
                "Average incremental weekly night orders "
                "per 1,000 assigned customers."
            )
        )

    with col2:

        st.metric(
            "Weeks 5–8",

            f"{late_effect * 1000:+.2f}",

            help=(
                "Average incremental weekly night orders "
                "per 1,000 assigned customers."
            )
        )

    with col3:

        st.metric(
            "Treatment effect decay",

            f"{effect_decay:.2f}%"
            if effect_decay is not None
            else "N/A",

            help=(
                "Relative reduction in absolute treatment "
                "effect between the first and final four weeks."
            )
        )

    left, right = st.columns(
        2,
        gap="medium"
    )

    with left:

        with st.container(border=True):

            st.subheader("Weekly treatment effect")

            st.caption(
                "Incremental orders per 1,000 assigned users"
            )

            st.plotly_chart(
                weekly_effect_chart(weekly),

                use_container_width=True,

                config=CHART_CONFIG,

                key="weekly_experiment_effect"
            )

    with right:

        with st.container(border=True):

            st.subheader("Weekly order frequency")

            st.caption(
                "Control versus free-delivery assignment"
            )

            st.plotly_chart(
                experiment_frequency_chart(weekly),

                use_container_width=True,

                config=CHART_CONFIG,

                key="weekly_experiment_frequency"
            )

    first_lift = weekly.iloc[0]["Lift (%)"]

    last_lift = weekly.iloc[-1]["Lift (%)"]

    change = float(
        novelty["Change in treatment effect"]
    )

    lower = float(novelty["95% CI lower"])

    upper = float(novelty["95% CI upper"])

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
                NOVELTY EFFECT
            </div>

            <div style="
                color: {COLORS['text']};
                font-size: 1.05rem;
                font-weight: 650;
                margin-bottom: 5px;
            ">
                The initial promotional advantage
                weakened over time
            </div>

            <div style="
                color: {COLORS['text']};
                font-size: 0.90rem;
                line-height: 1.6;
            ">
                Relative frequency lift declined from
                {first_lift:.2f}% in Week 1 to
                {last_lift:.2f}% in Week 8.
                The average weekly treatment effect changed by
                {change * 1000:+.2f} orders per 1,000 users
                between the first and final four weeks
                (95% CI: {lower * 1000:+.2f}
                to {upper * 1000:+.2f}).
            </div>

        </div>
        """
    )

    st.caption(
        "The decline is consistent with a novelty effect. "
        "The experiment does not establish customer behaviour "
        "after withdrawal of the fee waiver."
    )


# ---------------------------------------------------------
# Main experiment dashboard
# ---------------------------------------------------------

def render_experiment():
    """Render the full randomised experiment readout."""

    st.markdown(
        """
        <div class="page-eyebrow">
            Experiment and growth
        </div>

        <div class="page-title">
            Free delivery experiment
        </div>

        <div class="page-description">
            Evaluate the incremental demand, financial impact
            and persistence of the night delivery fee waiver.
        </div>
        """,
        unsafe_allow_html=True
    )

    try:

        reports = load_experiment_reports()

    except FileNotFoundError as error:

        st.error(str(error))
        return

    st.caption(
        "28 Sep – 22 Nov 2026 · Randomised assignment · "
        "Eight-week intention-to-treat analysis"
    )

    render_experiment_metrics(reports)

    render_experiment_integrity(reports)

    render_treatment_effects(reports)

    render_novelty_analysis(reports)

    with st.expander("Explore statistical results"):

        st.markdown("**Primary treatment outcomes**")

        st.dataframe(
            reports["effects"],
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            label="Download experiment outcomes",

            data=reports["effects"].to_csv(
                index=False
            ).encode("utf-8-sig"),

            file_name="zippto_experiment_outcomes.csv",

            mime="text/csv",

            key="download_experiment_effects"
        )

        st.markdown("**Weekly treatment effects**")

        st.dataframe(
            reports["weekly"],
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            label="Download weekly treatment effects",

            data=reports["weekly"].to_csv(
                index=False
            ).encode("utf-8-sig"),

            file_name="zippto_weekly_effects.csv",

            mime="text/csv",

            key="download_weekly_effects"
        )