"""Application entry point for Zippto Night Owl Analytics."""

import streamlit as st

from components.navigation import render_navigation
from components.filters import render_filters

from utils.data_loader import load_orders
from utils.theme import apply_theme

from views.overview import render_overview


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


# Shared navigation and reporting filters.
selected_page = render_navigation()

filtered_orders = render_filters(orders)


# Page routing
if selected_page == "Executive Overview":

    render_overview(filtered_orders)

elif selected_page == "Unit Economics":

    st.title("Unit economics")
    st.caption("Financial performance and operating efficiency.")

elif selected_page == "Customer Behaviour":

    st.title("Customer behaviour")
    st.caption("Repeat purchasing and customer engagement.")

elif selected_page == "Experiment Analysis":

    st.title("Experiment analysis")
    st.caption("Free-delivery effectiveness and commercial impact.")