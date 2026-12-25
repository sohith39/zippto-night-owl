"""Load validated datasets for local and deployed dashboards."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import pandas as pd
import streamlit as st

from cryptography.fernet import Fernet, InvalidToken


PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

DASHBOARD_DIR = PROJECT_ROOT / "dashboard" / "data"


@st.cache_data(show_spinner=False)
def _read_local_dataset(
    path: str,
    modified_time: int
) -> pd.DataFrame:
    """Read a locally prepared Parquet dataset."""

    with duckdb.connect(database=":memory:") as con:

        return con.read_parquet(path).df()


@st.cache_data(show_spinner=False)
def _read_encrypted_dataset(
    path: str,
    modified_time: int
) -> pd.DataFrame:
    """Decrypt a deployment dataset before loading it into DuckDB."""

    encryption_key = st.secrets["dashboard_data_key"]

    cipher = Fernet(encryption_key.encode())

    encrypted_data = Path(path).read_bytes()

    try:

        decrypted_data = cipher.decrypt(encrypted_data)

    except InvalidToken as error:

        raise ValueError(
            "The deployment dataset could not be decrypted. "
            "Verify the configured application secret."
        ) from error

    # Use a temporary directory so that decrypted Parquet files
    # are removed immediately after DuckDB finishes reading them.
    with TemporaryDirectory() as temp_dir:

        temporary_path = Path(temp_dir) / "report.parquet"

        temporary_path.write_bytes(decrypted_data)

        with duckdb.connect(database=":memory:") as con:

            dataset = con.read_parquet(
                str(temporary_path)
            ).df()

    return dataset


def load_dataset(filename: str) -> pd.DataFrame:
    """Select the appropriate local or deployment data source."""

    local_path = PROCESSED_DIR / filename

    encrypted_path = DASHBOARD_DIR / f"{filename}.enc"

    # Allows local testing of the production loading mechanism.
    deployment_mode = (
        os.getenv("ZIPPTO_DEPLOYMENT_MODE") == "1"
    )

    if local_path.exists() and not deployment_mode:

        return _read_local_dataset(
            str(local_path),
            local_path.stat().st_mtime_ns
        )

    if encrypted_path.exists():

        return _read_encrypted_dataset(
            str(encrypted_path),
            encrypted_path.stat().st_mtime_ns
        )

    raise FileNotFoundError(
        f"Required reporting dataset is unavailable: {filename}"
    )


def load_orders() -> pd.DataFrame:
    """Load the order-level reporting population."""

    return load_dataset(
        "dashboard_orders.parquet"
    )


def load_store_nights() -> pd.DataFrame:
    """Load the complete store-night operating calendar."""

    return load_dataset(
        "store_night_economics.parquet"
    )