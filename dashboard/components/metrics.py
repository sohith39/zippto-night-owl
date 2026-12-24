"""Calculate and render dashboard performance indicators."""

from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]

KPI_SQL_PATH = (
    PROJECT_ROOT
    / "sql"
    / "dashboard"
    / "02_dashboard_kpis.sql"
)


def calculate_kpis(orders: pd.DataFrame) -> dict:
    """Calculate KPIs using the selected order population."""

    query = KPI_SQL_PATH.read_text(encoding="utf-8")

    # Reuse the validated SQL measurement logic.
    # The deployment dataset uses a surrogate customer key.
    with duckdb.connect(database=":memory:") as con:

        con.register("selected_orders", orders)

        con.sql("""
            CREATE TEMP VIEW filtered_orders AS

            SELECT
                *,
                customer_key AS customer_id

            FROM selected_orders
        """)

        result = con.sql(query).df().iloc[0]

    return result.to_dict()


def format_currency(value: float) -> str:
    """Format monetary values using Indian reporting units."""

    sign = "−" if value < 0 else ""
    amount = abs(value)

    if amount >= 10_000_000:
        return f"{sign}₹{amount / 10_000_000:,.2f} Cr"

    if amount >= 100_000:
        return f"{sign}₹{amount / 100_000:,.2f} L"

    return f"{sign}₹{amount:,.2f}"


def render_kpis(metrics: dict):
    """Display the six mandatory dashboard KPIs."""

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        st.metric(
            label="Delivered orders",
            value=f"{metrics['delivered_orders']:,.0f}",
            help="Delivered orders within the selected filters."
        )

    with col2:
        st.metric(
            label="Gross GMV",
            value=format_currency(metrics["gross_gmv"]),
            help="Gross merchandise value before refunds."
        )

    with col3:
        st.metric(
            label="Average order value",
            value=format_currency(metrics["aov"]),
            help="Gross GMV divided by delivered orders."
        )

    col4, col5, col6 = st.columns(3, gap="medium")

    with col4:
        st.metric(
            label="Contribution per order",
            value=format_currency(metrics["cm_per_order"]),
            help=(
                "Contribution after rider, packaging and "
                "allocated night store operating costs."
            )
        )

    with col5:
        st.metric(
            label="Repeat customer rate",
            value=f"{metrics['repeat_rate_pct']:.2f}%",
            help=(
                "Percentage of active customers placing at least "
                "two orders within the selected filters."
            )
        )

    with col6:
        st.metric(
            label="On-time delivery",
            value=f"{metrics['on_time_pct']:.2f}%",
            help=(
                "Percentage of delivered orders completed "
                "within the promised delivery time."
            )
        )