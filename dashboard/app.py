"""Application entry point for Zippto Night Owl Analytics."""

import streamlit as st

from components.navigation import render_navigation
from components.filters import render_filters
from components.store_analysis import render_store_analysis
from components.simulator import render_simulator

from utils.data_loader import load_orders
from utils.theme import apply_theme

from views.overview import render_overview
from views.economics import render_economics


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


# Shared navigation and interactive filters.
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

    st.title("Customer behaviour")

    st.caption(
        "Repeat purchasing and customer engagement."
    )

elif selected_page == "Experiment Analysis":

    st.title("Experiment analysis")

    st.caption(
        "Free-delivery effectiveness and commercial impact."
    )