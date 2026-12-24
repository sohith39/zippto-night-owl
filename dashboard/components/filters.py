"""Shared dashboard filters and store-level drill-down."""

import pandas as pd
import streamlit as st


def reset_filters():
    """Restore all reporting filters to their default values."""

    st.session_state["filter_city"] = []
    st.session_state["filter_week"] = []
    st.session_state["filter_band"] = "All"
    st.session_state["filter_group"] = "All"
    st.session_state["filter_store"] = []


def render_filters(orders: pd.DataFrame) -> pd.DataFrame:
    """Apply selected reporting dimensions to delivered orders."""

    with st.sidebar:

        st.caption("FILTERS")

        # Geography
        cities = sorted(orders["city"].unique())

        selected_cities = st.multiselect(
            "City",
            options=cities,
            placeholder="All cities",
            key="filter_city"
        )

        # Reporting period
        weeks = sorted(orders["launch_week"].unique().tolist())

        selected_weeks = st.multiselect(
            "Launch week",
            options=weeks,
            format_func=lambda week: f"Week {week}",
            placeholder="All weeks",
            key="filter_week"
        )

        # Day and night classification
        selected_band = st.selectbox(
            "Hour band",
            options=["All", "Day", "Night"],
            key="filter_band"
        )

        # Randomised experiment assignment
        selected_group = st.selectbox(
            "Experiment group",
            options=["All", "control", "free_delivery"],
            format_func=lambda group: {
                "All": "All groups",
                "control": "Control",
                "free_delivery": "Free delivery"
            }[group],
            key="filter_group"
        )

        st.divider()

        st.caption("DRILL-DOWN")

        # Restrict available stores to the selected geography.
        available_orders = orders

        if selected_cities:
            available_orders = available_orders[
                available_orders["city"].isin(selected_cities)
            ]

        if selected_band != "All":
            available_orders = available_orders[
                available_orders["hour_band"] == selected_band
            ]

        available_stores = sorted(
            available_orders["store_id"].unique()
        )

        # Remove selections that are no longer applicable.
        if "filter_store" in st.session_state:
            st.session_state["filter_store"] = [
                store
                for store in st.session_state["filter_store"]
                if store in available_stores
            ]

        selected_stores = st.multiselect(
            "Store",
            options=available_stores,
            placeholder="All available stores",
            key="filter_store"
        )

        st.button(
            "Reset filters",
            key="reset_all_filters",
            on_click=reset_filters,
            use_container_width=True
        )

    # Combine the selected conditions into one filter mask.
    mask = pd.Series(True, index=orders.index)

    if selected_cities:
        mask &= orders["city"].isin(selected_cities)

    if selected_weeks:
        mask &= orders["launch_week"].isin(selected_weeks)

    if selected_band != "All":
        mask &= orders["hour_band"].eq(selected_band)

    if selected_group != "All":
        mask &= orders["experiment_group"].eq(selected_group)

    if selected_stores:
        mask &= orders["store_id"].isin(selected_stores)

    return orders.loc[mask]