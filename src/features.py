"""Derived transaction attributes for business analysis."""

import pandas as pd


DATA_START = pd.Timestamp("2026-08-03", tz="Asia/Kolkata")
LAUNCH_DATE = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")


def create_order_features(orders: pd.DataFrame) -> pd.DataFrame:
    """Derive time, launch and delivery performance attributes."""

    df = orders.copy()

    timestamps = df["created_at_ist"]

    # Use local calendar dates for operational reporting.
    df["order_date"] = timestamps.dt.normalize()
    df["order_hour"] = timestamps.dt.hour
    df["day_of_week"] = timestamps.dt.day_name()
    df["is_weekend"] = timestamps.dt.dayofweek.ge(5)

    # Weeks are relative to the observation period, starting Monday.
    df["week_number"] = (
        (df["order_date"] - DATA_START).dt.days // 7 + 1
    )

    df["week_start"] = (
        df["order_date"]
        - pd.to_timedelta(timestamps.dt.dayofweek, unit="D")
    )

    # Night covers midnight inclusive to 04:00 exclusive.
    df["is_night"] = df["order_hour"].lt(4)

    df["hour_band"] = df["is_night"].map({
        True: "Night",
        False: "Day"
    })

    df["is_post_launch"] = timestamps.ge(LAUNCH_DATE)

    # Pre-launch purchases have no experiment week.
    launch_week = (
        (df["order_date"] - LAUNCH_DATE).dt.days // 7 + 1
    )

    df["launch_week"] = (
        launch_week.where(df["is_post_launch"]).astype("Int64")
    )

    # A delivery exactly on the promised minute is on time.
    df["is_on_time"] = (
        df["delivered_minutes"] <= df["promised_minutes"]
    )

    df["delivery_variance"] = (
        df["delivered_minutes"] - df["promised_minutes"]
    )

    df["promo_applied"] = df["promo_code"].notna()

    return df