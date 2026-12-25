"""Application entry point for Zippto Night Owl Analytics."""

import streamlit as st

from components.navigation import render_navigation
from components.filters import render_filters
from components.store_analysis import render_store_analysis
from components.simulator import render_simulator
from components.retention import render_retention
from components.spillover import render_spillover

from utils.data_loader import load_orders
from utils.theme import apply_theme

from views.overview import render_overview
from views.economics import render_economics
from views.customers import render_customers


st.set_page_config(
    page_title="Zippto | Night Owl Analytics",
    page_icon="🦊",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_theme()


# Load the shared reporting dataset.
try:

    orders = load_orders()

except FileNotFoundError as error:

    st.error(str(error))
    st.stop()


# Shared navigation and interactive reporting filters.
selected_page = render_navigation()

filtered_orders = render_filters(orders)


# Dashboard page routing.
if selected_page == "Executive Overview":

    render_overview(filtered_orders)

elif selected_page == "Unit Economics":

    render_economics(filtered_orders)

    render_store_analysis(filtered_orders)

    render_simulator()

elif selected_page == "Customer Behaviour":

    # Engagement follows all selected order filters.
    render_customers(filtered_orders)

    # Cohorts require the complete observation window.
    render_retention(orders)

    # Research findings preserve the original study population.
    render_spillover()

elif selected_page == "Experiment Analysis":

    st.title("Experiment analysis")

    st.caption(
        "Free-delivery effectiveness and commercial impact."
    )