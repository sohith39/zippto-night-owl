"""Application entry point for Zippto Night Owl Analytics."""

import streamlit as st

from components.navigation import render_navigation
from components.filters import render_filters

from components.store_analysis import render_store_analysis
from components.simulator import render_simulator

from components.retention import render_retention
from components.spillover import render_spillover

from components.experiment_commercial import (
    render_experiment_commercial
)

from utils.data_loader import load_orders
from utils.theme import apply_theme

from views.overview import render_overview
from views.economics import render_economics
from views.customers import render_customers
from views.experiment import render_experiment


st.set_page_config(
    page_title="Zippto | Night Owl Analytics",
    page_icon="🦊",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_theme()


# Shared dashboard navigation
selected_page = render_navigation()


# Experiment analysis retains the original randomised
# population and complete eight-week study window.
if selected_page == "Experiment Analysis":

    filter_keys = [
        "filter_city",
        "filter_week",
        "filter_band",
        "filter_group",
        "filter_store"
    ]

    # Preserve operational selections during navigation.
    for key in filter_keys:

        if key in st.session_state:

            st.session_state[key] = st.session_state[key]

    with st.sidebar:

        st.caption("EXPERIMENT DESIGN")

        st.markdown("**Randomised A/B test**")

        st.caption("28 Sep – 22 Nov 2026")

        st.divider()

        st.caption("CONTROL")

        st.markdown("₹25 night delivery fee")

        st.caption("TREATMENT")

        st.markdown("Free night delivery")

        st.divider()

        st.caption("ANALYSIS POPULATION")

        st.markdown("42,000 assigned customers")

        st.markdown("4 cities")

        st.markdown("8 launch weeks")

        st.caption(
            "All assigned customers are retained, including "
            "customers who placed no night orders."
        )

        st.caption(
            "Operational filters are disabled to preserve "
            "the original randomised comparison."
        )

    render_experiment()

    render_experiment_commercial()


else:

    # Operational dashboards use the shared reporting dataset.
    try:

        orders = load_orders()

    except FileNotFoundError as error:

        st.error(str(error))
        st.stop()

    filtered_orders = render_filters(orders)


    # Executive performance
    if selected_page == "Executive Overview":

        render_overview(filtered_orders)


    # Financial performance and decision support
    elif selected_page == "Unit Economics":

        render_economics(filtered_orders)

        render_store_analysis(filtered_orders)

        render_simulator()


    # Customer engagement and retention research
    elif selected_page == "Customer Behaviour":

        render_customers(filtered_orders)

        render_retention(orders)

        render_spillover()