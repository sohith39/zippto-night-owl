"""Shared visual design system for Zippto Night Owl Analytics."""

import streamlit as st


# Brand and interface colours
COLORS = {
    "background": "#FAF9F6",
    "surface": "#FFFFFF",

    "orange": "#D9682D",
    "orange_dark": "#AD461B",
    "orange_light": "#FCEDE4",

    "olive": "#596B3B",
    "olive_dark": "#35452C",
    "olive_light": "#E9EEE2",

    "text": "#252820",
    "text_secondary": "#6E7168",
    "border": "#E8E5DE",
    "grid": "#ECEAE5",

    "positive": "#42734C",
    "negative": "#B44343",
    "negative_light": "#FAECEA",
    "neutral": "#A69B89"
}


# Consistent category colours across dashboard pages
CHART_COLORS = {
    "Day": "#718653",
    "Night": "#D9682D",
    "control": "#718653",
    "free_delivery": "#D9682D",
    "positive": COLORS["positive"],
    "negative": COLORS["negative"],
    "fixed_cost": COLORS["neutral"]
}


def apply_theme():
    """Apply shared typography, spacing and interface styles."""

    st.markdown(
        f"""
        <style>

        /* Application background */

        .stApp {{
            background-color: {COLORS["background"]};
            color: {COLORS["text"]};
        }}

        /* Main content spacing */

        .block-container {{
            padding-top: 2.8rem;
            padding-bottom: 3rem;
            padding-left: 3rem;
            padding-right: 3rem;
            max-width: 1600px;
        }}

        /* Typography */

        h1, h2, h3, h4 {{
            color: {COLORS["olive_dark"]};
            letter-spacing: -0.03em;
        }}

        h1 {{
            font-size: 2rem;
            font-weight: 700;
        }}

        h2 {{
            font-size: 1.5rem;
            font-weight: 650;
        }}

        h3 {{
            font-size: 1.1rem;
            font-weight: 600;
        }}

        /* Sidebar */

        [data-testid="stSidebar"] {{
            background-color: {COLORS["surface"]};
            border-right: 1px solid {COLORS["border"]};
        }}

        [data-testid="stSidebar"] > div:first-child {{
            padding-top: 1.5rem;
        }}

        /* Native metric cards */

        [data-testid="stMetric"] {{
            background-color: {COLORS["surface"]};
            border: 1px solid {COLORS["border"]};
            border-radius: 16px;
            padding: 20px;
        }}

        [data-testid="stMetricLabel"] {{
            color: {COLORS["text_secondary"]};
            font-size: 0.85rem;
            font-weight: 500;
        }}

        [data-testid="stMetricValue"] {{
            color: {COLORS["text"]};
            font-weight: 650;
            letter-spacing: -0.04em;
        }}

        /* Buttons */

        .stButton > button {{
            border-radius: 10px;
            font-weight: 500;
            transition: all 0.15s ease;
        }}

        /* Dividers */

        hr {{
            border-color: {COLORS["border"]};
            margin-top: 1.5rem;
            margin-bottom: 1.5rem;
        }}

        /* Dashboard branding */

        .brand-logo {{
            font-size: 2.1rem;
            font-weight: 800;
            letter-spacing: -0.07em;
            line-height: 1.1;
            color: {COLORS["olive_dark"]};
        }}

        .brand-accent {{
            color: {COLORS["orange"]};
        }}

        .brand-caption {{
            font-size: 0.72rem;
            font-weight: 600;
            color: {COLORS["text_secondary"]};
            letter-spacing: 0.14em;
            text-transform: uppercase;
            margin-top: 8px;
        }}

        /* Page headings */

        .page-eyebrow {{
            color: {COLORS["orange_dark"]};
            font-size: 0.74rem;
            font-weight: 650;
            letter-spacing: 0.13em;
            text-transform: uppercase;
            margin-bottom: 8px;
        }}

        .page-title {{
            color: {COLORS["olive_dark"]};
            font-size: 2.15rem;
            line-height: 1.2;
            font-weight: 700;
            letter-spacing: -0.045em;
            margin-bottom: 8px;
        }}

        .page-description {{
            color: {COLORS["text_secondary"]};
            font-size: 0.95rem;
            line-height: 1.6;
            margin-bottom: 20px;
        }}

        /* Responsive spacing for smaller screens */

        @media (max-width: 768px) {{

            .block-container {{
                padding-left: 1rem;
                padding-right: 1rem;
            }}

            .page-title {{
                font-size: 1.65rem;
            }}

        }}

        </style>
        """,
        unsafe_allow_html=True
    )