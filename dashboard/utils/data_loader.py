"""Load and cache validated dashboard datasets."""

from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

DASHBOARD_DIR = PROJECT_ROOT / "dashboard" / "data"


def get_dataset_path(filename: str) -> Path:
    """Locate the dashboard dataset in the current environment."""

    local_path = PROCESSED_DIR / filename
    deployment_path = DASHBOARD_DIR / filename

    if local_path.exists():
        return local_path

    if deployment_path.exists():
        return deployment_path

    raise FileNotFoundError(
        f"Required dashboard dataset is missing: {filename}"
    )


@st.cache_data(show_spinner=False)
def _read_orders(path: str, modified_time: int) -> pd.DataFrame:
    """Cache orders until the underlying dataset changes."""

    with duckdb.connect(database=":memory:") as con:

        orders = con.read_parquet(path).df()

    return orders


def load_orders() -> pd.DataFrame:
    """Load the prepared order-level reporting dataset."""

    path = get_dataset_path("dashboard_orders.parquet")

    return _read_orders(
        str(path),
        path.stat().st_mtime_ns
    )