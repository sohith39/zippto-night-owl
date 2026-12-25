"""Daytime purchasing and fee-waiver spillover findings."""

from pathlib import Path

import pandas as pd
import streamlit as st

from components.metrics import format_currency
from utils.theme import COLORS


PROJECT_ROOT = Path(__file__).resolve().parents[2]

REPORT_DIR = (
    PROJECT_ROOT
    / "reports"
    / "customer_behaviour"
)


@st.cache_data(show_spinner=False)
def read_report(
    path: str,
    modified_time: int
) -> pd.DataFrame:
    """Load an aggregated research report."""

    return pd.read_csv(path)


def load_report(filename: str) -> pd.DataFrame:
    """Locate and load a validated customer analysis report."""

    path = REPORT_DIR / filename

    if not path.exists():

        raise FileNotFoundError(
            f"Missing analytical report: {filename}"
        )

    return read_report(
        str(path),
        path.stat().st_mtime_ns
    )


def render_spillover():
    """Present the full-study daytime spillover analysis."""

    st.divider()

    st.markdown(
        """
        <div class="page-eyebrow">
            Growth research
        </div>
        """,
        unsafe_allow_html=True
    )

    st.header("Does night delivery build daytime demand?")

    st.caption(
        "Full-study findings · 42,000 assigned customers · "
        "Eight post-launch weeks"
    )

    st.caption(
        "These research findings retain the original study "
        "population and are independent of sidebar filters."
    )

    try:

        adoption = load_report(
            "adoption_comparison.csv"
        )

        behaviour = load_report(
            "behaviour_tests.csv"
        )

        spillover = load_report(
            "spillover_tests.csv"
        )

        commercial = load_report(
            "commercial_spillover.csv"
        )

    except FileNotFoundError as error:

        st.error(str(error))
        return

    adoption = adoption.set_index(
        "night_adoption"
    )

    commercial = commercial.set_index(
        "metric"
    )["value"]

    night = adoption.loc["Night customer"]

    non_night = adoption.loc["Non-night customer"]

    difference = (
        night["avg_post_launch_day_orders"]
        - non_night["avg_post_launch_day_orders"]
    )

    # -----------------------------------------------------
    # Observational comparison
    # -----------------------------------------------------

    with st.container(border=True):

        st.subheader("Daytime purchasing comparison")

        st.caption(
            "Average activity per customer, including "
            "customers with zero daytime orders"
        )

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Night adopters",

                f"{night['avg_post_launch_day_orders']:.4f}",

                help="Average daytime orders per night adopter."
            )

        with col2:

            st.metric(
                "Non-adopters",

                f"{non_night['avg_post_launch_day_orders']:.4f}",

                help="Average daytime orders per non-adopter."
            )

        with col3:

            st.metric(
                "Difference",

                f"{difference:+.4f}",

                help="Difference in daytime orders per customer."
            )

        comparison = pd.DataFrame({

            "Metric": [
                "Customers",
                "Pre-launch orders/customer",
                "Daytime orders/customer",
                "Daytime GMV/customer (₹)",
                "Daytime variable CM/customer (₹)",
                "Daytime active (%)"
            ],

            "Night adopters": [
                night["customers"],
                night["avg_pre_launch_orders"],
                night["avg_post_launch_day_orders"],
                night["avg_post_launch_day_gmv"],
                night["day_variable_cm_per_customer"],
                night["daytime_active_pct"]
            ],

            "Non-adopters": [
                non_night["customers"],
                non_night["avg_pre_launch_orders"],
                non_night["avg_post_launch_day_orders"],
                non_night["avg_post_launch_day_gmv"],
                non_night["day_variable_cm_per_customer"],
                non_night["daytime_active_pct"]
            ]
        })

        st.dataframe(
            comparison.round(4),
            hide_index=True,
            use_container_width=True
        )

        daytime_test = behaviour.loc[
            behaviour["Metric"]
            == "Post-launch daytime orders"
        ].iloc[0]

        lower = daytime_test["95% CI lower"]
        upper = daytime_test["95% CI upper"]

        adjusted_p = daytime_test["Adjusted p-value"]

        _ = st.html(
            f"""
            <div style="
                background-color: {COLORS['olive_light']};
                border-left: 4px solid {COLORS['olive']};
                border-radius: 12px;
                padding: 18px 24px;
                margin-top: 8px;
            ">

                <div style="
                    color: {COLORS['olive_dark']};
                    font-weight: 650;
                    font-size: 1rem;
                    margin-bottom: 6px;
                ">
                    No statistically detectable difference
                    in daytime frequency
                </div>

                <div style="
                    color: {COLORS['text']};
                    font-size: 0.9rem;
                    line-height: 1.6;
                ">
                    Night adopters and non-adopters displayed
                    nearly identical daytime purchasing activity.
                    The estimated difference was
                    {difference:+.4f} orders per customer,
                    with a 95% confidence interval of
                    [{lower:+.4f}, {upper:+.4f}].
                    Holm-adjusted p-value: {adjusted_p:.4f}.
                </div>

            </div>
            """
        )

        st.caption(
            "Night adoption is self-selected. This comparison "
            "describes customer behaviour and cannot establish "
            "the causal effect of launching night delivery."
        )

    # -----------------------------------------------------
    # Randomised experiment commercial spillover
    # -----------------------------------------------------

    with st.container(border=True):

        st.subheader("Did free delivery create broader value?")

        st.caption(
            "Estimated contribution changes per assigned "
            "customer from the randomised fee-waiver experiment"
        )

        night_impact = commercial[
            "Night CM change per user"
        ]

        daytime_impact = commercial[
            "Daytime CM change per user"
        ]

        combined_impact = commercial[
            "Combined CM change per user"
        ]

        offset = commercial[
            "Estimated night loss offset (%)"
        ]

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "Night CM change",
                format_currency(night_impact)
            )

        with col2:

            st.metric(
                "Daytime CM change",
                format_currency(daytime_impact)
            )

        with col3:

            st.metric(
                "Combined CM change",
                format_currency(combined_impact)
            )

        with col4:

            st.metric(
                "Estimated offset",
                f"{offset:.2f}%",

                help=(
                    "Estimated daytime contribution improvement "
                    "divided by the estimated night contribution "
                    "reduction."
                )
            )

        combined_test = spillover.loc[
            spillover["Metric"]
            == "Total variable CM per user"
        ].iloc[0]

        adjusted_p = combined_test[
            "Adjusted p-value"
        ]

        estimated_impact = commercial[
            "Estimated combined CM impact"
        ]

        _ = st.html(
            f"""
            <div style="
                background-color: {COLORS['orange_light']};
                border-left: 4px solid {COLORS['orange_dark']};
                border-radius: 12px;
                padding: 18px 24px;
                margin-top: 10px;
            ">

                <div style="
                    color: {COLORS['orange_dark']};
                    font-weight: 650;
                    font-size: 1rem;
                    margin-bottom: 6px;
                ">
                    Estimated daytime gains only partially
                    offset nighttime losses
                </div>

                <div style="
                    color: {COLORS['text']};
                    font-size: 0.9rem;
                    line-height: 1.6;
                ">
                    The estimated daytime contribution improvement
                    offset {offset:.2f}% of the nighttime
                    contribution reduction. The combined impact
                    was estimated at
                    {format_currency(estimated_impact)}
                    across the treatment population.
                    The combined contribution result remained
                    inconclusive after multiple-testing adjustment
                    (adjusted p = {adjusted_p:.4f}).
                </div>

            </div>
            """
        )

        st.caption(
            "The estimated daytime contribution improvement "
            "was also statistically inconclusive."
        )

    with st.expander("Explore statistical evidence"):

        st.markdown("**Night adoption comparison**")

        st.dataframe(
            behaviour.round(5),

            hide_index=True,

            use_container_width=True
        )

        st.markdown("**Randomised experiment spillover**")

        st.dataframe(
            spillover.round(5),

            hide_index=True,

            use_container_width=True
        )

        st.caption(
            "Confidence intervals are individual 95% intervals. "
            "Significance classifications use Holm-adjusted "
            "p-values within each analytical comparison."
        )

        st.download_button(
            label="Download spillover analysis",

            data=spillover.to_csv(
                index=False
            ).encode("utf-8-sig"),

            file_name="zippto_spillover_analysis.csv",

            mime="text/csv",

            key="spillover_download"
        )