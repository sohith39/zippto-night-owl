"""Night adoption and customer retention analysis."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components.charts import apply_chart_theme
from utils.theme import COLORS


CHART_CONFIG = {
    "displayModeBar": False,
    "responsive": True
}


# ---------------------------------------------------------
# Cohort population
# ---------------------------------------------------------

def get_cohort_population(
    orders: pd.DataFrame
) -> pd.DataFrame:
    """Select night orders while retaining the full study window."""

    night_orders = orders.loc[
        orders["hour_band"] == "Night"
    ].copy()

    cities = st.session_state.get("filter_city", [])

    stores = st.session_state.get("filter_store", [])

    group = st.session_state.get("filter_group", "All")

    if cities:

        night_orders = night_orders.loc[
            night_orders["city"].isin(cities)
        ]

    if stores:

        night_orders = night_orders.loc[
            night_orders["store_id"].isin(stores)
        ]

    if group != "All":

        night_orders = night_orders.loc[
            night_orders["experiment_group"] == group
        ]

    # Launch-week filtering is intentionally excluded.
    # Cohorts require the complete observation window.
    return night_orders


# ---------------------------------------------------------
# Retention calculations
# ---------------------------------------------------------

def calculate_retention(
    orders: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Construct acquisition cohorts and exact-week retention."""

    # A customer is counted once per active launch week.
    activity = (
        orders[
            ["customer_key", "launch_week"]
        ]
        .drop_duplicates()
        .copy()
    )

    activity["cohort_week"] = (
        activity.groupby("customer_key")["launch_week"]
        .transform("min")
    )

    activity["week_offset"] = (
        activity["launch_week"]
        - activity["cohort_week"]
    )

    # Each customer's first observed purchase determines
    # their acquisition cohort within the selected geography.
    cohort_sizes = (
        activity.groupby("cohort_week")["customer_key"]
        .nunique()
        .reindex(range(1, 9), fill_value=0)
        .rename("customers")
        .reset_index()
    )

    retention = (
        activity.groupby(
            ["cohort_week", "week_offset"]
        )["customer_key"]
        .nunique()
        .unstack()
        .reindex(
            index=range(1, 9),
            columns=range(8)
        )
    )

    # An observable week without activity is zero retention.
    # A future week outside the study window is unobservable.
    retention = retention.fillna(0).astype(float)

    cohort_counts = cohort_sizes.set_index(
        "cohort_week"
    )["customers"]

    retention = (
        retention.div(
            cohort_counts.where(cohort_counts > 0),
            axis=0
        ) * 100
    )

    for cohort_week in retention.index:

        for offset in retention.columns:

            if cohort_week + offset > 8:

                retention.loc[
                    cohort_week, offset
                ] = float("nan")

    return cohort_sizes, retention


# ---------------------------------------------------------
# Acquisition chart
# ---------------------------------------------------------

def acquisition_chart(cohort_sizes: pd.DataFrame):
    """Display first-time night customers by launch week."""

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=cohort_sizes["cohort_week"],

            y=cohort_sizes["customers"],

            marker_color=COLORS["orange"],

            text=cohort_sizes["customers"].map(
                lambda value: f"{value:,}"
            ),

            textposition="outside",

            hovertemplate=(
                "<b>Week %{x}</b><br>"
                "First-time customers: %{y:,}"
                "<extra></extra>"
            ),

            cliponaxis=False
        )
    )

    fig = apply_chart_theme(fig, height=330)

    fig.update_layout(
        showlegend=False,
        bargap=0.32,
        hovermode="closest"
    )

    fig.update_xaxes(
        tickmode="array",
        tickvals=list(range(1, 9)),
        ticktext=[f"W{i}" for i in range(1, 9)]
    )

    fig.update_yaxes(
        tickformat=",",

        range=[
            0,
            max(
                cohort_sizes["customers"].max() * 1.25,
                1
            )
        ]
    )

    return fig


# ---------------------------------------------------------
# Retention heatmap
# ---------------------------------------------------------

def retention_heatmap(
    retention: pd.DataFrame,
    cohort_sizes: pd.DataFrame
):
    """Display exact-week retention by acquisition cohort."""

    x_labels = [
        f"W+{int(offset)}"
        for offset in retention.columns
    ]

    y_labels = [
        f"W{int(week)} · {int(size):,}"
        for week, size in zip(
            cohort_sizes["cohort_week"],
            cohort_sizes["customers"]
        )
    ]

    fig = go.Figure(
        go.Heatmap(
            z=retention.to_numpy(dtype=float),

            x=x_labels,
            y=y_labels,

            zmin=0,
            zmax=100,

            colorscale=[
                [0.00, "#FAF9F6"],
                [0.15, "#E9EEE2"],
                [0.30, "#B8C9A5"],
                [0.40, "#8DA573"],
                [0.60, "#718653"],
                [0.80, "#596B3B"],
                [1.00, "#35452C"]
            ],

            xgap=4,
            ygap=4,

            hoverongaps=False,

            colorbar=dict(
                title="Retention",
                ticksuffix="%",
                thickness=12,
                len=0.85
            ),

            hovertemplate=(
                "<b>Cohort %{y}</b><br>"
                "%{x}<br>"
                "Retention: %{z:.2f}%"
                "<extra></extra>"
            )
        )
    )

    # Only annotate observable cohort periods.
    for row_index, row in enumerate(retention.index):

        for column_index, column in enumerate(
            retention.columns
        ):

            value = retention.loc[row, column]

            if pd.isna(value):
                continue

            font_colour = (
                "#FFFFFF"
                if value >= 55
                else COLORS["text"]
            )

            fig.add_annotation(
                x=x_labels[column_index],
                y=y_labels[row_index],

                text=f"{value:.1f}%",

                showarrow=False,

                font=dict(
                    size=12,
                    color=font_colour
                )
            )

    fig = apply_chart_theme(fig, height=410)

    fig.update_layout(
        hovermode="closest",

        margin=dict(
            l=15,
            r=20,
            t=30,
            b=15
        )
    )

    fig.update_xaxes(
        side="top",
        showgrid=False
    )

    fig.update_yaxes(
        autorange="reversed",
        showgrid=False
    )

    return fig


# ---------------------------------------------------------
# Retention dashboard
# ---------------------------------------------------------

def render_retention(orders: pd.DataFrame):
    """Render night customer acquisition and retention."""

    st.divider()

    st.markdown(
        """
        <div class="page-eyebrow">
            Customer lifecycle
        </div>
        """,
        unsafe_allow_html=True
    )

    st.header("Night adoption and retention")

    st.caption(
        "Customers grouped by their first night order "
        "within the selected geographical population."
    )

    st.caption(
        "Full eight-week observation window · Night orders only · "
        "City, store and experiment group filters apply."
    )

    night_orders = get_cohort_population(orders)

    if night_orders.empty:

        st.info(
            "No night orders are available for the "
            "selected stores or customer group."
        )

        return

    cohort_sizes, retention = calculate_retention(
        night_orders
    )

    total_customers = cohort_sizes[
        "customers"
    ].sum()

    early_adopters = cohort_sizes.loc[
        cohort_sizes["cohort_week"] <= 4,
        "customers"
    ].sum()

    early_adoption_share = (
        early_adopters / total_customers * 100
    )

    # Weight retention by eligible cohort sizes.
    weights = cohort_sizes.set_index(
        "cohort_week"
    )["customers"]

    def weighted_rate(offset):

        valid = retention[offset].notna()

        eligible = weights[valid].sum()

        if eligible == 0:
            return None

        return (
            retention.loc[valid, offset]
            .mul(weights[valid])
            .sum()
            / eligible
        )

    week_one = weighted_rate(1)
    week_four = weighted_rate(4)
    week_seven = weighted_rate(7)

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "First four weeks adoption",
            f"{early_adoption_share:.2f}%",

            help=(
                "Share of observed night customers whose "
                "first night purchase occurred in weeks 1–4."
            )
        )

    with col2:

        st.metric(
            "W+1 retention",

            f"{week_one:.2f}%"
            if week_one is not None
            else "N/A"
        )

    with col3:

        st.metric(
            "W+4 retention",

            f"{week_four:.2f}%"
            if week_four is not None
            else "N/A"
        )

    with col4:

        st.metric(
            "W+7 retention",

            f"{week_seven:.2f}%"
            if week_seven is not None
            else "N/A",

            help=(
                "Only the first acquisition cohort has "
                "seven observable follow-up weeks."
            )
        )

    with st.container(border=True):

        st.subheader("First-time night customers")

        st.caption(
            "Customers making their first observed "
            "night purchase in each launch week"
        )

        st.plotly_chart(
            acquisition_chart(cohort_sizes),

            use_container_width=True,

            config=CHART_CONFIG,

            key="night_customer_acquisition"
        )

        st.caption(
            "First-time adoption naturally slows as the "
            "remaining population of non-adopters declines."
        )

    with st.container(border=True):

        st.subheader("Weekly retention cohorts")

        st.caption(
            "Rows show acquisition week and cohort size. "
            "Columns show weeks since first night purchase."
        )

        st.plotly_chart(
            retention_heatmap(
                retention,
                cohort_sizes
            ),

            use_container_width=True,

            config=CHART_CONFIG,

            key="night_customer_retention"
        )

        st.caption(
            "Blank cells represent unobservable follow-up "
            "periods or empty cohorts. Customers may skip "
            "a week and return in a later week."
        )

    with st.expander("Explore retention data"):

        export = retention.copy()

        export.columns = [
            f"W+{int(column)}"
            for column in export.columns
        ]

        export.insert(
            0,
            "Cohort size",
            weights
        )

        export = export.reset_index()

        st.dataframe(
            export.round(2),

            hide_index=True,

            use_container_width=True
        )

        st.download_button(
            label="Download retention cohorts",

            data=export.round(2).to_csv(
                index=False
            ).encode("utf-8-sig"),

            file_name="zippto_retention_cohorts.csv",

            mime="text/csv",

            key="retention_cohort_download"
        )