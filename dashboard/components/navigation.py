"""Sidebar branding and dashboard navigation."""

import streamlit as st


def render_navigation():
    """Render the shared sidebar and return the selected page."""

    with st.sidebar:

        st.markdown(
            """
            <div class="brand-logo">
                zippto<span class="brand-accent">.</span>
            </div>

            <div class="brand-caption">
                Night Owl Analytics
            </div>
            """,
            unsafe_allow_html=True
        )

        st.divider()

        st.caption("WORKSPACE")

        selected_page = st.radio(
            label="Dashboard navigation",
            options=[
                "Executive Overview",
                "Unit Economics",
                "Customer Behaviour",
                "Experiment Analysis"
            ],
            label_visibility="collapsed",
            key="dashboard_navigation"
        )

        st.divider()

    return selected_page