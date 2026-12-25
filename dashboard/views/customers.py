"""Customer engagement, purchasing frequency and persistence."""

import pandas as pd
import streamlit as st

from components.customer_charts import (
    frequency_distribution_chart,
    active_weeks_chart,
    calculate_frequency_distribution,
    calculate_active_weeks
)

from utils.theme import COLORS


CHART_CONFIG = {
    "displayModeBar": False,
    "responsive": True
}


# ---------------------------------------------------------
# Customer-level analytical model
# ---------------------------------------------------------

def calculate_customer_activity(
    orders: pd.DataFrame
) -> pd.DataFrame:
    """Aggregate filtered orders to one row per active customer."""

    customers = (
        orders.groupby(
            "customer_key",
            as_index=False
        )
        .agg(
            total_orders=("customer_key", "size"),

            active_weeks=("launch_week", "nunique"),

            total_gmv=("gmv", "sum"),

            total_cm=("contribution_margin", "sum"),

            first_week=("launch_week", "min"),

            last_week=("launch_week", "max")
        )
    )

    # Customer classifications must be recalculated
    # whenever the dashboard filters change.
    customers["is_repeat"] = (
        customers["total_orders"] >= 2
    )

    customers["is_multiweek"] = (
        customers["active_weeks"] >= 2
    )

    customers["is_frequent"] = (
        customers["total_orders"] >= 5
    )

    return customers


# ---------------------------------------------------------
# Customer engagement KPI cards
# ---------------------------------------------------------

def render_customer_metrics(
    customers: pd.DataFrame,
    available_weeks: int
):
    """Display active-customer engagement indicators."""

    active_customers = len(customers)

    repeat_rate = (
        customers["is_repeat"].mean() * 100
    )

    multiweek_rate = (
        customers["is_multiweek"].mean() * 100
    )

    average_orders = customers["total_orders"].mean()

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            label="Active customers",

            value=f"{active_customers:,}",

            help=(
                "Unique customers with at least one delivered "
                "order within the selected filters."
            )
        )

    with col2:

        st.metric(
            label="Repeat customer rate",

            value=f"{repeat_rate:.2f}%",

            help=(
                "Active customers placing at least two "
                "delivered orders in the selected population."
            )
        )

    with col3:

        st.metric(
            label="Orders per customer",

            value=f"{average_orders:.2f}",

            help=(
                "Delivered orders divided by unique "
                "active customers."
            )
        )

    with col4:

        st.metric(
            label="Multiweek activity",

            value=(
                f"{multiweek_rate:.2f}%"
                if available_weeks >= 2
                else "N/A"
            ),

            help=(
                "Share of active customers ordering in at "
                "least two distinct selected weeks. "
                "Requires multiple observable weeks."
            )
        )


# ---------------------------------------------------------
# Dynamic engagement interpretation
# ---------------------------------------------------------

def render_customer_insight(
    customers: pd.DataFrame,
    available_weeks: int
):
    """Explain repeat purchasing and active-week persistence."""

    repeat_customers = int(
        customers["is_repeat"].sum()
    )

    multiweek_customers = int(
        customers["is_multiweek"].sum()
    )

    frequent_customers = customers.loc[
        customers["is_frequent"]
    ]

    frequent_share = (
        len(frequent_customers)
        / len(customers)
        * 100
    )

    frequent_order_share = (
        frequent_customers["total_orders"].sum()
        / customers["total_orders"].sum()
        * 100
    )

    if available_weeks < 2:

        headline = "Single-week purchasing activity"

        description = (
            f"{repeat_customers:,} customers placed multiple "
            f"orders within the selected week. "
            f"Select additional weeks to evaluate "
            f"purchasing persistence."
        )

    elif repeat_customers == 0:

        headline = "No repeat purchases in the selected population"

        description = (
            "Each active customer placed one delivered order "
            "within the selected reporting period."
        )

    else:

        persistence_share = (
            multiweek_customers
            / repeat_customers
            * 100
        )

        headline = (
            f"{persistence_share:.2f}% of repeat customers "
            f"ordered across multiple weeks"
        )

        description = (
            f"Customers placing five or more orders represent "
            f"{frequent_share:.2f}% of active customers "
            f"and account for {frequent_order_share:.2f}% "
            f"of delivered orders."
        )

    _ = st.html(
        f"""
        <div style="
            background-color: {COLORS['olive_light']};
            border-left: 4px solid {COLORS['olive']};
            border-radius: 12px;
            padding: 18px 24px;
            margin: 8px 0 12px 0;
        ">

            <div style="
                color: {COLORS['olive_dark']};
                font-size: 0.72rem;
                font-weight: 700;
                letter-spacing: 0.13em;
                margin-bottom: 6px;
            ">
                ENGAGEMENT INSIGHT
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

        </div>
        """
    )


# ---------------------------------------------------------
# Customer behaviour page
# ---------------------------------------------------------

def render_customers(orders: pd.DataFrame):
    """Render customer engagement for the selected population."""

    st.markdown(
        """
        <div class="page-eyebrow">
            Growth and engagement
        </div>

        <div class="page-title">
            Customer behaviour
        </div>

        <div class="page-description">
            Explore purchasing frequency, repeat behaviour
            and customer engagement across launch weeks.
        </div>
        """,
        unsafe_allow_html=True
    )

    if orders.empty:

        st.info(
            "No delivered orders match the selected filters. "
            "Try changing your selection."
        )

        return

    customers = calculate_customer_activity(orders)

    available_weeks = orders["launch_week"].nunique()

    selected_bands = " & ".join(
        sorted(orders["hour_band"].unique())
    )

    st.caption(
        f"{selected_bands} · "
        f"{len(customers):,} active customers · "
        f"{len(orders):,} delivered orders · "
        f"{available_weeks} observed launch weeks"
    )

    # Customer engagement metrics
    render_customer_metrics(
        customers,
        available_weeks
    )

    # Dynamic interpretation
    render_customer_insight(
        customers,
        available_weeks
    )

    # Behavioural visualisations
    left, right = st.columns(2, gap="medium")

    with left:

        with st.container(border=True):

            st.subheader("Purchasing frequency")

            st.caption(
                "Customer concentration and contribution "
                "to delivered order volume"
            )

            st.plotly_chart(
                frequency_distribution_chart(customers),

                use_container_width=True,

                config=CHART_CONFIG,

                key="customer_frequency_distribution"
            )

            frequent_orders = customers.loc[
                customers["is_frequent"],
                "total_orders"
            ].sum()

            frequent_order_share = (
                frequent_orders / len(orders) * 100
            )

            st.caption(
                f"Customers with 5+ orders generated "
                f"{frequent_order_share:.2f}% of selected demand."
            )

    with right:

        with st.container(border=True):

            st.subheader("Purchasing persistence")

            st.caption(
                "Distribution of customers by distinct "
                "weeks with delivered orders"
            )

            st.plotly_chart(
                active_weeks_chart(
                    customers,
                    available_weeks
                ),

                use_container_width=True,

                config=CHART_CONFIG,

                key="customer_active_weeks"
            )

            average_weeks = customers[
                "active_weeks"
            ].mean()

            st.caption(
                f"Customers were active in an average of "
                f"{average_weeks:.2f} selected weeks."
            )

    # Supporting analytical tables
    with st.expander("Explore customer engagement data"):

        frequency = calculate_frequency_distribution(
            customers
        )

        active_weeks = calculate_active_weeks(
            customers,
            available_weeks
        )

        st.markdown("**Purchasing frequency**")

        st.dataframe(
            frequency.round(2),
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            label="Download frequency distribution",

            data=frequency.round(2).to_csv(
                index=False
            ).encode("utf-8-sig"),

            file_name="zippto_customer_frequency.csv",

            mime="text/csv",

            key="customer_frequency_download"
        )

        st.markdown("**Active purchasing weeks**")

        st.dataframe(
            active_weeks.round(2),
            hide_index=True,
            use_container_width=True
        )

        st.download_button(
            label="Download active week distribution",

            data=active_weeks.round(2).to_csv(
                index=False
            ).encode("utf-8-sig"),

            file_name="zippto_active_weeks.csv",

            mime="text/csv",

            key="active_weeks_download"
        )

    with st.expander("Customer metric definitions"):

        st.markdown(
            """
            **Active customer**

            A customer with at least one delivered order
            within the current selection.

            **Repeat customer**

            An active customer with at least two delivered
            orders within the current selection.

            **Multiweek customer**

            A customer placing orders in two or more
            distinct selected launch weeks.

            **Frequent customer**

            A customer with at least five delivered orders.
            This threshold is used for descriptive segmentation.

            **Interpretation**

            Repeat purchasing can occur within a single week.
            Multiweek activity provides an additional measure
            of purchasing persistence.

            Customers who first order later in the reporting
            period have fewer opportunities to appear in
            multiple active weeks.
            """
        )