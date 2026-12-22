"""Cleaning functions for Zippto transaction data."""

import pandas as pd


IST = "Asia/Kolkata"


def normalise_timestamps(orders: pd.DataFrame) -> pd.DataFrame:
    """Convert mixed UTC and local timestamps to timezone-aware IST."""

    df = orders.copy()

    timestamps = df["created_at"]

    if timestamps.isna().any():
        raise ValueError("Missing transaction timestamps detected.")

    utc_mask = timestamps.str.endswith("Z")

    # Profiling established that legacy POS records use UTC
    # while app timestamps are already recorded in local time.
    if not df["source_system"].isin(["app", "legacy_pos"]).all():
        raise ValueError("Unexpected timestamp source system.")

    if not utc_mask.eq(df["source_system"].eq("legacy_pos")).all():
        raise ValueError("Timestamp format conflicts with source system.")

    utc_times = pd.to_datetime(
        timestamps[utc_mask],
        format="%Y-%m-%dT%H:%M:%SZ",
        utc=True,
        errors="raise"
    ).dt.tz_convert(IST)

    local_times = pd.to_datetime(
        timestamps[~utc_mask],
        format="%Y-%m-%d %H:%M:%S",
        errors="raise"
    ).dt.tz_localize(IST)

    # Restore the original row alignment after parsing each source.
    df["created_at_ist"] = pd.concat(
        [utc_times, local_times]
    ).reindex(df.index)

    return df


def standardise_cities(
    orders: pd.DataFrame,
    stores: pd.DataFrame
) -> pd.DataFrame:
    """Standardise transaction cities using the store master."""

    df = orders.copy()

    # A store ID must uniquely identify a store and its city.
    if stores["store_id"].isna().any() or stores["store_id"].duplicated().any():
        raise ValueError("Missing or duplicate store IDs in store master.")

    if stores["city"].isna().any():
        raise ValueError("Missing city in store master.")

    store_cities = stores.set_index("store_id")["city"]

    # Retain the original city label for audit and reconciliation.
    df["city_standardised"] = df["store_id"].map(store_cities)

    if df["city_standardised"].isna().any():
        raise ValueError("Transactions contain unmatched store IDs.")

    return df

def remove_duplicates(orders: pd.DataFrame) -> pd.DataFrame:
    """Retain one record per validated transaction ID."""

    audit_columns = {"city", "created_at", "source_system"}

    business_columns = [
        col for col in orders.columns
        if col not in audit_columns
    ]

    if orders["order_id"].isna().any():
        raise ValueError("Missing transaction IDs detected.")

    # Repeated IDs must agree on all standardised business attributes.
    repeated = orders.loc[
        orders.duplicated(subset="order_id", keep=False)
    ]

    conflicts = (
        repeated[business_columns]
        .groupby("order_id")
        .nunique(dropna=False)
        .gt(1)
    )

    if conflicts.any().any():
        raise ValueError(
            "Conflicting transaction records require investigation."
        )

    return (
        orders.drop_duplicates(subset="order_id", keep="first")
        .reset_index(drop=True)
    )

def remove_test_orders(orders: pd.DataFrame) -> pd.DataFrame:
    """Exclude transactions explicitly flagged as test records."""

    if orders["is_test"].isna().any():
        raise ValueError("Missing test flags require investigation.")

    if not pd.api.types.is_bool_dtype(orders["is_test"]):
        raise TypeError("Expected a boolean test flag.")

    return orders.loc[~orders["is_test"]].copy().reset_index(drop=True)

def reconcile_refunds(orders: pd.DataFrame) -> pd.DataFrame:
    """Associate refunds with their original delivered purchases."""

    delivered = orders.loc[
        orders["status"].eq("DELIVERED")
    ].copy()

    refunds = orders.loc[
        orders["status"].eq("REFUNDED")
    ].copy()

    if not delivered["order_id"].is_unique:
        raise ValueError("Duplicate delivered order IDs detected.")

    if not refunds["order_id"].str.endswith("-R").all():
        raise ValueError("Unexpected refund identifier format.")

    refunds["parent_order_id"] = (
        refunds["order_id"].str.removesuffix("-R")
    )

    # Prevent unmatched refunds from disappearing during the join.
    if not refunds["parent_order_id"].isin(delivered["order_id"]).all():
        raise ValueError("Refunds without a delivered parent detected.")

    if refunds["gmv"].isna().any() or refunds["gmv"].ge(0).any():
        raise ValueError("Invalid refund amounts detected.")

    # Consolidate refunds at the original purchase level.
    refund_totals = (
        refunds.groupby("parent_order_id")["gmv"]
        .sum()
        .mul(-1)
        .round(2)
    )

    delivered["refund_amount"] = (
        delivered["order_id"].map(refund_totals).fillna(0)
    )

    if delivered["refund_amount"].gt(delivered["gmv"]).any():
        raise ValueError("Refund total exceeds original purchase GMV.")

    delivered["net_gmv"] = (
        delivered["gmv"] - delivered["refund_amount"]
    ).round(2)

    delivered["is_refunded"] = delivered["refund_amount"].gt(0)

    return delivered.reset_index(drop=True)