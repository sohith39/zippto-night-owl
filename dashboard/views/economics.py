"""Unit economics and contribution margin analysis."""

import pandas as pd
import streamlit as st

from components.metrics import format_currency
from components.financial_charts import contribution_waterfall

from utils.theme import COLORS


def render_financial_metrics(orders: pd.DataFrame):
    """Display the main financial performance indicators."""

    total_revenue = orders["net_revenue"].sum()

    variable_cm = orders["variable_contribution"].sum()

    allocated_cost = orders["allocated_store_cost"].sum()

    total_cm = orders["contribution_margin"].sum()

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            label="Net revenue",
            value=format_currency(total_revenue),
            help=(
                "Merchandise margin after discounts "
                "plus delivery fees."
            )
        )

    with col2:

        st.metric(
            label="Variable contribution",
            value=format_currency(variable_cm),
            help=(
                "Net revenue less rider and packaging costs."
            )
        )

    with col3:

        st.metric(
            label="Allocated store costs",
            value=format_currency(allocated_cost),
            help=(
                "Night operating costs allocated to the "
                "selected orders."
            )
        )

    with col4:

        st.metric(
            label="Contribution margin",
            value=format_currency(total_cm),
            help=(
                "Variable contribution less allocated "
                "store operating costs."
            )
        )


def render_revenue_bridge(orders: pd.DataFrame):
    """Explain how merchandise value becomes goods margin."""

    average_gmv = orders["gmv"].mean()

    average_discount = orders["discount"].mean()

    discounted_gmv = average_gmv - average_discount

    goods_margin = orders["merchandise_margin"].mean()

    # Derive the effective margin rate from the financial model.
    effective_rate = (
        goods_margin / discounted_gmv * 100
        if discounted_gmv > 0
        else 0
    )

    _ = st.html(
        f"""
        <div style="
            background-color: {COLORS['olive_light']};
            border-radius: 12px;
            padding: 18px 22px;
            margin-top: 8px;
            margin-bottom: 8px;
        ">

            <div style="
                color: {COLORS['olive_dark']};
                font-size: 0.73rem;
                font-weight: 700;
                letter-spacing: 0.12em;
                margin-bottom: 8px;
            ">
                MERCHANDISE ECONOMICS · PER ORDER
            </div>

            <div style="
                color: {COLORS['text']};
                font-size: 1.04rem;
                line-height: 1.8;
                font-weight: 500;
            ">
                ₹{average_gmv:,.2f} GMV
                &nbsp;−&nbsp;
                ₹{average_discount:,.2f} discount
                &nbsp;=&nbsp;
                ₹{discounted_gmv:,.2f} discounted GMV
            </div>

            <div style="
                color: {COLORS['olive_dark']};
                font-size: 0.92rem;
                margin-top: 4px;
            ">
                Applying a {effective_rate:.0f}% merchandise
                margin generates
                <strong>₹{goods_margin:,.2f}</strong>
                per delivered order.
            </div>

        </div>
        """
    )


def create_financial_breakdown(
    orders: pd.DataFrame
) -> pd.DataFrame:
    """Build the financial reconciliation table."""

    components = {
        "Gross GMV": orders["gmv"].sum(),

        "Discounts": -orders["discount"].sum(),

        "Discounted GMV": (
            orders["gmv"].sum()
            - orders["discount"].sum()
        ),

        "Merchandise margin": (
            orders["merchandise_margin"].sum()
        ),

        "Delivery fees": orders["delivery_fee"].sum(),

        "Net revenue": orders["net_revenue"].sum(),

        "Rider costs": -orders["rider_cost"].sum(),

        "Packaging costs": -orders["packaging_cost"].sum(),

        "Variable contribution": (
            orders["variable_contribution"].sum()
        ),

        "Allocated store costs": (
            -orders["allocated_store_cost"].sum()
        ),

        "Contribution margin": (
            orders["contribution_margin"].sum()
        )
    }

    breakdown = pd.DataFrame({
        "Component": list(components.keys()),
        "Total (₹)": list(components.values())
    })

    breakdown["Per order (₹)"] = (
        breakdown["Total (₹)"] / len(orders)
    )

    return breakdown


def render_margin_insight(orders: pd.DataFrame):
    """Explain the financial implications of the current filters."""

    variable_cm = orders["variable_contribution"].sum()

    allocated_cost = orders["allocated_store_cost"].sum()

    contribution = orders["contribution_margin"].sum()

    variable_per_order = variable_cm / len(orders)

    store_cost_per_order = allocated_cost / len(orders)

    cm_per_order = contribution / len(orders)

    if allocated_cost > 0 and contribution < 0:

        headline = "Operating costs exceed contribution"

        description = (
            f"Each selected order generates "
            f"{format_currency(variable_per_order)} "
            f"before store costs. An allocated store expense of "
            f"{format_currency(store_cost_per_order)} per order "
            f"results in a contribution loss of "
            f"{format_currency(abs(cm_per_order))}."
        )

        background = COLORS["orange_light"]
        accent = COLORS["orange_dark"]

    elif contribution < 0:

        headline = "Negative variable contribution"

        description = (
            f"The selected orders lose "
            f"{format_currency(abs(cm_per_order))} per order "
            f"after the included costs."
        )

        background = COLORS["negative_light"]
        accent = COLORS["negative"]

    elif abs(contribution) < 0.005:

        headline = "Break-even performance"

        description = (
            "Revenue covers the included operating costs."
        )

        background = COLORS["olive_light"]
        accent = COLORS["olive_dark"]

    else:

        headline = "Positive contribution margin"

        description = (
            f"The selected orders generate "
            f"{format_currency(cm_per_order)} per order "
            f"after rider, packaging and allocated "
            f"store operating costs."
        )

        background = COLORS["olive_light"]
        accent = COLORS["olive_dark"]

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
                FINANCIAL INTERPRETATION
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


def render_economics(orders: pd.DataFrame):
    """Render the financial performance dashboard."""

    st.markdown(
        """
        <div class="page-eyebrow">
            Financial performance
        </div>

        <div class="page-title">
            Unit economics
        </div>

        <div class="page-description">
            Understand how merchandise margins, delivery fees
            and operating costs determine profitability.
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

    selected_bands = " & ".join(
        sorted(orders["hour_band"].unique())
    )

    st.caption(
        f"{selected_bands} · "
        f"{len(orders):,} delivered orders · "
        f"{orders['city'].nunique()} cities · "
        f"{orders['store_id'].nunique()} stores"
    )

    # Financial KPI cards
    render_financial_metrics(orders)

    # Explain the merchandise margin calculation.
    render_revenue_bridge(orders)

    # Contribution margin waterfall
    with st.container(border=True):

        st.subheader("Contribution margin waterfall")

        st.caption(
            "Average revenue and cost components "
            "per delivered order"
        )

        st.plotly_chart(
            contribution_waterfall(orders),
            use_container_width=True,
            config={
                "displayModeBar": False,
                "responsive": True
            },
            key="contribution_waterfall"
        )

        st.caption(
            "All values are expressed in rupees per order. "
            "Store costs retain their original store-night "
            "allocation."
        )

    # Financial interpretation
    render_margin_insight(orders)

    # Detailed financial reconciliation
    with st.expander("View detailed financial breakdown"):

        breakdown = create_financial_breakdown(orders)

        display_breakdown = breakdown.copy()

        for column in ["Total (₹)", "Per order (₹)"]:

            display_breakdown[column] = (
                display_breakdown[column].map(
                    lambda value: (
                        f"₹{value:,.2f}"
                        if value >= 0
                        else f"−₹{abs(value):,.2f}"
                    )
                )
            )

        st.dataframe(
            display_breakdown,
            hide_index=True,
            use_container_width=True
        )

        st.caption(
            "The breakdown includes intermediate subtotals. "
            "Summing every row would double-count revenue."
        )

        st.download_button(
            label="Download financial breakdown",
            data=breakdown.round(2).to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="zippto_financial_breakdown.csv",
            mime="text/csv",
            key="download_financial_breakdown"
        )

    with st.expander("Calculation methodology"):

        st.markdown(
            """
            **Merchandise margin**

            22% × (GMV − Discount)

            **Net revenue**

            Merchandise margin + Delivery fee

            **Variable contribution**

            Net revenue − Rider cost − Packaging cost

            **Contribution margin**

            Variable contribution − Allocated store cost

            **Store operating costs**

            ₹2,300 per night-enabled store per operating night,
            allocated equally across delivered orders within
            that store-night.

            **Refund treatment**

            The primary calculation follows the supplied
            merchandise margin formula. Refunds are reported
            separately through net GMV and refund sensitivity
            analysis.

            **Interpretation**

            Contribution margin measures profitability after
            the included costs. It does not represent company
            net profit.
            """
        )