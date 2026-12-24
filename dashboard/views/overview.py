"""Executive overview of Zippto's operational performance."""

import pandas as pd
import streamlit as st

from components.metrics import calculate_kpis, render_kpis

from components.insights import render_executive_insight

from components.charts import (
    weekly_order_chart,
    city_margin_chart,
    hourly_demand_chart,
    delivery_performance_chart
)


def create_summary_export(orders: pd.DataFrame) -> pd.DataFrame:
    """Aggregate filtered orders for business reporting."""

    summary = (
        orders.groupby(
            [
                "city",
                "store_id",
                "launch_week",
                "hour_band",
                "experiment_group"
            ],
            as_index=False,
            observed=True
        )
        .agg(
            delivered_orders=("customer_key", "size"),
            active_customers=("customer_key", "nunique"),
            gross_gmv=("gmv", "sum"),
            net_gmv=("net_gmv", "sum"),
            refunds=("refund_amount", "sum"),
            aov=("gmv", "mean"),
            total_cm=("contribution_margin", "sum"),
            cm_per_order=("contribution_margin", "mean"),
            on_time_pct=("is_on_time", "mean")
        )
    )

    summary["on_time_pct"] *= 100

    return summary.round(2)


def render_overview(orders: pd.DataFrame):
    """Render the executive dashboard for the selected population."""

    st.markdown(
        """
        <div class="page-eyebrow">
            Business performance
        </div>

        <div class="page-title">
            Executive overview
        </div>

        <div class="page-description">
            Monitor demand, customer behaviour and the financial
            performance of Zippto's midnight delivery service.
        </div>
        """,
        unsafe_allow_html=True
    )

    # Prevent invalid calculations for empty filter selections.
    if orders.empty:

        st.info(
            "No delivered orders match the selected filters. "
            "Try changing your selection."
        )

        return

    metrics = calculate_kpis(orders)

    # Reporting scope
    city_count = orders["city"].nunique()
    store_count = orders["store_id"].nunique()
    week_count = orders["launch_week"].nunique()

    st.caption(
        f"{city_count} {'city' if city_count == 1 else 'cities'} · "
        f"{store_count} {'store' if store_count == 1 else 'stores'} · "
        f"{week_count} launch {'week' if week_count == 1 else 'weeks'} · "
        f"{int(metrics['active_customers']):,} active customers"
    )

    # Mandatory dashboard metrics
    render_kpis(metrics)

    # Financial interpretation
    render_executive_insight(orders, metrics)

    chart_config = {
        "displayModeBar": False,
        "responsive": True
    }

    # -----------------------------------------------------
    # Row 1: Demand and geographical profitability
    # -----------------------------------------------------

    left, right = st.columns(
        [1.15, 1],
        gap="medium"
    )

    with left:

        with st.container(border=True):

            st.subheader("Weekly order trends")

            trend_mode = st.radio(
                "Trend measurement",
                options=["Order volume", "Indexed growth"],
                horizontal=True,
                label_visibility="collapsed",
                key="weekly_trend_mode"
            )

            indexed = trend_mode == "Indexed growth"

            if indexed:

                st.caption(
                    "First observed week per series = 100"
                )

            else:

                st.caption(
                    "Delivered orders by launch week"
                )

            st.plotly_chart(
                weekly_order_chart(
                    orders,
                    indexed=indexed
                ),
                use_container_width=True,
                config=chart_config,
                key="weekly_order_trend"
            )

    with right:

        with st.container(border=True):

            st.subheader("Profitability by city")

            st.caption(
                "Contribution margin per delivered order"
            )

            st.plotly_chart(
                city_margin_chart(orders),
                use_container_width=True,
                config=chart_config,
                key="city_profitability"
            )

    # -----------------------------------------------------
    # Row 2: Hourly demand and delivery performance
    # -----------------------------------------------------

    left, right = st.columns(
        [1.15, 1],
        gap="medium"
    )

    with left:

        with st.container(border=True):

            st.subheader("Hourly demand distribution")

            st.caption(
                "Delivered orders by placement hour in IST"
            )

            st.plotly_chart(
                hourly_demand_chart(orders),
                use_container_width=True,
                config=chart_config,
                key="hourly_demand"
            )

            # Calculate the peak hour within the current filters.
            hourly_counts = orders.groupby("order_hour").size()

            peak_hour = int(hourly_counts.idxmax())

            peak_share = (
                hourly_counts.max() / len(orders) * 100
            )

            peak_label = (
                f"{peak_hour % 12 or 12} "
                f"{'AM' if peak_hour < 12 else 'PM'}"
            )

            st.caption(
                f"Peak hour: {peak_label} IST · "
                f"{peak_share:.2f}% of selected orders"
            )

    with right:

        with st.container(border=True):

            st.subheader("Delivery performance")

            st.caption(
                "Average promised and actual delivery times"
            )

            st.plotly_chart(
                delivery_performance_chart(orders),
                use_container_width=True,
                config=chart_config,
                key="delivery_performance"
            )

            # Evaluate delivery speed using a common threshold.
            within_ten = (
                orders["delivered_minutes"].le(10).mean()
                * 100
            )

            st.caption(
                f"{within_ten:.2f}% of selected orders "
                "were delivered within 10 minutes."
            )

    # -----------------------------------------------------
    # Downloadable reporting summary
    # -----------------------------------------------------

    st.divider()

    with st.expander("Explore and download performance data"):

        summary = create_summary_export(orders)

        st.caption(
            "Aggregated by city, store, launch week, "
            "hour band and experiment group."
        )

        st.dataframe(
            summary,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            label="Download summary CSV",
            data=summary.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="zippto_performance_summary.csv",
            mime="text/csv",
            key="download_performance_summary"
        )

        st.caption(
            "Active customer counts may overlap across rows. "
            "Recalculate ratios from underlying totals when "
            "combining reporting groups."
        )