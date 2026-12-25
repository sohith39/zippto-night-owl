"""Load validated experiment reports for dashboard presentation."""

from pathlib import Path

import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]

EXPERIMENT_DIR = (
    PROJECT_ROOT / "reports" / "experiment"
)


REPORT_FILES = {
    "effects": "treatment_effects.csv",
    "weekly": "weekly_treatment_effects.csv",
    "population": "experiment_population.csv",
    "assignment": "assignment_summary.csv",
    "balance": "baseline_balance.csv",
    "compliance": "treatment_compliance.csv",
    "pricing": "pricing_scenarios.csv",
    "commercial": "commercial_impact.csv",
    "bridge": "financial_bridge.csv",
    "novelty": "novelty_test.csv",
    "srm": "sample_ratio_mismatch.csv",
    "subsidy": "subsidy_economics.csv"
}


@st.cache_data(show_spinner=False)
def _read_experiment_report(
    path: str,
    modified_time: int
) -> pd.DataFrame:
    """Cache individual reports until their source changes."""

    return pd.read_csv(path)


def load_experiment_reports() -> dict:
    """Load aggregated outputs from the experiment notebook."""

    reports = {}

    for name, filename in REPORT_FILES.items():

        path = EXPERIMENT_DIR / filename

        if not path.exists():

            raise FileNotFoundError(
                f"Missing experiment report: {filename}"
            )

        reports[name] = _read_experiment_report(
            str(path),
            path.stat().st_mtime_ns
        )

    return reports


def report_to_series(report: pd.DataFrame) -> pd.Series:
    """Convert a metric-value report into a labelled series."""

    return report.set_index("Metric")["Value"]


def find_metric(
    effects: pd.DataFrame,
    search_text: str
) -> pd.Series:
    """Retrieve one experiment outcome by its metric label."""

    matches = effects.loc[
        effects["Metric"].str.contains(
            search_text,
            case=False,
            regex=False,
            na=False
        )
    ]

    if len(matches) != 1:

        raise ValueError(
            f"Expected one experiment metric matching "
            f"'{search_text}', found {len(matches)}."
        )

    return matches.iloc[0]