import numpy as np
import pandas as pd


METRICS = [
    "orders",
    "revenue",
    "avg_order_value",
    "avg_delivery_delay_days",
    "late_delivery_rate",
]


def detect_anomalies(
    df,
    window=7,
    threshold=2.5,
):
    """
    Detect statistically unusual business metrics.

    Method:
        - Use only previous observations as the baseline.
        - Baseline = rolling mean + rolling standard deviation.
        - Score = (current value - baseline mean) / baseline std.
        - Flag when absolute Z-score > threshold.

    The function handles missing values safely and does not
    calculate anomalies until enough historical observations
    are available.

    Severity:
        |Z| >= 5  -> Critical
        |Z| >= 3  -> Warning
        |Z| > 2.5 -> Low
    """

    required_columns = ["Date"] + METRICS

    # ---------------------------------------------------------
    # 1. Validate required columns
    # ---------------------------------------------------------

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if window < 3:
        raise ValueError(
            "window must be at least 3."
        )

    if threshold <= 0:
        raise ValueError(
            "threshold must be greater than 0."
        )

    # ---------------------------------------------------------
    # 2. Prepare data
    # ---------------------------------------------------------

    working_df = df.copy()

    working_df["Date"] = pd.to_datetime(
        working_df["Date"],
        errors="coerce",
    )

    if working_df["Date"].isna().any():
        raise ValueError(
            "Invalid dates found in the input data."
        )

    working_df = (
        working_df
        .sort_values("Date")
        .reset_index(drop=True)
    )

    results = []

    # ---------------------------------------------------------
    # 3. Analyse each business metric independently
    # ---------------------------------------------------------

    for metric in METRICS:

        series = pd.to_numeric(
            working_df[metric],
            errors="coerce",
        )

        for current_index in range(len(working_df)):

            current_value = series.iloc[current_index]

            # Missing current value cannot be classified.
            if pd.isna(current_value):
                continue

            # -------------------------------------------------
            # Use previous available observations only.
            #
            # This is important for avg_delivery_delay_days:
            # a missing delivery value should not become zero
            # and should not count as an observation.
            # -------------------------------------------------

            previous_values = (
                series.iloc[:current_index]
                .dropna()
                .tail(window)
            )

            # Not enough history yet.
            if len(previous_values) < window:
                continue

            baseline_mean = previous_values.mean()
            baseline_std = previous_values.std()

            # -------------------------------------------------
            # Zero-variation baseline
            # -------------------------------------------------

            if pd.isna(baseline_std) or baseline_std == 0:
                # If the recent observations are identical,
                # there is no statistically meaningful Z-score.
                #
                # Do not manufacture an artificial score.
                continue

            z_score = (
                (current_value - baseline_mean)
                / baseline_std
            )

            if pd.isna(z_score):
                continue

            # -------------------------------------------------
            # Anomaly threshold
            # -------------------------------------------------

            if abs(z_score) <= threshold:
                continue

            abs_z = abs(z_score)

            if abs_z >= 5:
                severity = "Critical"

            elif abs_z >= 3:
                severity = "Warning"

            else:
                severity = "Low"

            results.append(
                {
                    "Date": working_df.loc[
                        current_index,
                        "Date",
                    ],
                    "Metric": metric,
                    "Value": round(
                        float(current_value),
                        2,
                    ),
                    "Z_Score": round(
                        float(z_score),
                        2,
                    ),
                    "Direction": (
                        "Increase"
                        if z_score > 0
                        else "Decrease"
                    ),
                    "Severity": severity,
                }
            )

    # ---------------------------------------------------------
    # 4. Return a consistent DataFrame
    # ---------------------------------------------------------

    return pd.DataFrame(
        results,
        columns=[
            "Date",
            "Metric",
            "Value",
            "Z_Score",
            "Direction",
            "Severity",
        ],
    )