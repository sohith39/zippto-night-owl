"""Load and cache validated dashboard datasets."""

from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

DASHBOARD_DIR = PROJECT_ROOT / "dashboard" / "data"


def get_dataset_path(filename: str) -> Path:
    """Locate a reporting dataset in the current environment."""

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
def _read_dataset(
    path: str,
    modified_time: int
) -> pd.DataFrame:
    """Cache a dataset until the underlying file changes."""

    with duckdb.connect(database=":memory:") as con:

        dataset = con.read_parquet(path).df()

    return dataset


def load_orders() -> pd.DataFrame:
    """Load the order-level reporting dataset."""

    path = get_dataset_path("dashboard_orders.parquet")

    return _read_dataset(
        str(path),
        path.stat().st_mtime_ns
    )


def load_store_nights() -> pd.DataFrame:
    """Load the complete night operating calendar."""

    path = get_dataset_path(
        "store_night_economics.parquet"
    )

    return _read_dataset(
        str(path),
        path.stat().st_mtime_ns
    )