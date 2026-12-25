"""Visualisations for the randomised free-delivery experiment."""

import pandas as pd
import plotly.graph_objects as go

from components.charts import apply_chart_theme
from utils.theme import COLORS, CHART_COLORS


# ---------------------------------------------------------
# Treatment effect and statistical uncertainty
# ---------------------------------------------------------

def treatment_effect_chart(
    metric: pd.Series,
    unit: str
):
    """Display an absolute treatment effect and its 95% CI."""

    effect = float(metric["Difference"])

    lower = float(metric["CI lower"])

    upper = float(metric["CI upper"])

    significant = (
        str(metric["Significant"]).lower() == "yes"
    )

    # Neutral colouring indicates statistical uncertainty.
    if not significant:

        colour = COLORS["neutral"]

    elif effect >= 0:

        colour = COLORS["positive"]

    else:

        colour = COLORS["negative"]

    fig = go.Figure()

    # Zero represents no estimated treatment effect.
    fig.add_vline(
        x=0,
        line_dash="dash",
        line_width=1.5,
        line_color=COLORS["text_secondary"]
    )

    fig.add_trace(
        go.Scatter(
            x=[effect],
            y=[0],

            mode="markers",

            marker=dict(
                size=15,
                color=colour,
                line=dict(
                    color="#FFFFFF",
                    width=2
                )
            ),

            error_x=dict(
                type="data",
                symmetric=False,

                array=[upper - effect],
                arrayminus=[effect - lower],

                thickness=3,
                width=9,
                color=colour
            ),

            customdata=[
                [lower, upper]
            ],

            hovertemplate=(
                "Difference: %{x:.4f}<br>"
                "95% CI: [%{customdata[0]:.4f}, "
                "%{customdata[1]:.4f}]"
                "<extra></extra>"
            )
        )
    )

    # Ensure the zero-effect reference remains visible.
    minimum = min(lower, 0)
    maximum = max(upper, 0)

    padding = max(
        (maximum - minimum) * 0.18,
        0.001
    )

    fig = apply_chart_theme(fig, height=220)

    fig.update_layout(
        showlegend=False,
        hovermode="closest",

        margin=dict(
            l=20,
            r=20,
            t=20,
            b=35
        )
    )

    fig.update_xaxes(
        title_text=unit,
        range=[minimum - padding, maximum + padding],

        showgrid=True,
        gridcolor=COLORS["grid"]
    )

    fig.update_yaxes(
        visible=False,
        range=[-0.5, 0.5]
    )

    return fig


# ---------------------------------------------------------
# Weekly treatment effect
# ---------------------------------------------------------

def weekly_effect_chart(
    weekly: pd.DataFrame
):
    """Display incremental night orders per 1,000 assigned users."""

    data = weekly.sort_values("Week").copy()

    # Scale absolute effects and their confidence intervals
    # together to preserve the statistical measurement unit.
    data["effect_per_1000"] = (
        data["Absolute effect"] * 1000
    )

    data["lower_per_1000"] = (
        data["CI lower"] * 1000
    )

    data["upper_per_1000"] = (
        data["CI upper"] * 1000
    )

    fig = go.Figure()

    # Upper confidence limit
    fig.add_trace(
        go.Scatter(
            x=data["Week"],
            y=data["upper_per_1000"],

            mode="lines",

            line=dict(width=0),

            hoverinfo="skip",
            showlegend=False
        )
    )

    # Lower confidence limit with shaded interval
    fig.add_trace(
        go.Scatter(
            x=data["Week"],
            y=data["lower_per_1000"],

            mode="lines",

            line=dict(width=0),

            fill="tonexty",

            fillcolor="rgba(217, 104, 45, 0.16)",

            name="95% confidence interval",

            hoverinfo="skip"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=data["Week"],

            y=data["effect_per_1000"],

            name="Treatment effect",

            mode="lines+markers",

            line=dict(
                color=COLORS["orange"],
                width=3
            ),

            marker=dict(
                size=9,
                color=COLORS["orange"],

                line=dict(
                    color="#FFFFFF",
                    width=2
                )
            ),

            customdata=data[
                [
                    "Lift (%)",
                    "lower_per_1000",
                    "upper_per_1000",
                    "Adjusted p-value"
                ]
            ].to_numpy(),

            hovertemplate=(
                "<b>Week %{x}</b><br>"
                "Incremental orders: %{y:.2f}<br>"
                "Relative lift: %{customdata[0]:.2f}%<br>"
                "95% CI: [%{customdata[1]:.2f}, "
                "%{customdata[2]:.2f}]<br>"
                "Adjusted p: %{customdata[3]:.3g}"
                "<extra></extra>"
            )
        )
    )

    fig = apply_chart_theme(fig, height=365)

    fig.add_hline(
        y=0,

        line_dash="dash",
        line_color=COLORS["text_secondary"],
        line_width=1.3
    )

    fig.update_xaxes(
        tickmode="array",

        tickvals=list(range(1, 9)),

        ticktext=[
            f"W{i}" for i in range(1, 9)
        ]
    )

    fig.update_yaxes(
        title_text="Extra orders per 1,000 users"
    )

    return fig


# ---------------------------------------------------------
# Weekly control versus treatment frequency
# ---------------------------------------------------------

def experiment_frequency_chart(
    weekly: pd.DataFrame
):
    """Compare observed weekly order frequency by assignment."""

    data = weekly.sort_values("Week").copy()

    fig = go.Figure()

    groups = [
        (
            "Control frequency",
            "Control",
            CHART_COLORS["control"]
        ),

        (
            "Treatment frequency",
            "Free delivery",
            CHART_COLORS["free_delivery"]
        )
    ]

    for column, label, colour in groups:

        fig.add_trace(
            go.Scatter(
                x=data["Week"],

                y=data[column] * 1000,

                name=label,

                mode="lines+markers",

                line=dict(
                    color=colour,
                    width=3
                ),

                marker=dict(
                    size=8,
                    color=colour,

                    line=dict(
                        color="#FFFFFF",
                        width=2
                    )
                ),

                hovertemplate=(
                    f"{label}: "
                    "%{y:.2f} orders per 1,000 users"
                    "<extra></extra>"
                )
            )
        )

    fig = apply_chart_theme(fig, height=365)

    fig.update_xaxes(
        tickmode="array",

        tickvals=list(range(1, 9)),

        ticktext=[
            f"W{i}" for i in range(1, 9)
        ]
    )

    fig.update_yaxes(
        title_text="Orders per 1,000 assigned users"
    )

    return fig