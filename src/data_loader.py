import pandas as pd


REQUIRED_COLUMNS = [
    "Date",
    "orders",
    "revenue",
    "avg_order_value",
    "avg_delivery_delay_days",
    "late_delivery_rate"
]


def load_data(file_path):
    """Load and validate processed business metrics."""

    if file_path.endswith(".csv"):
        df = pd.read_csv(file_path)

    elif file_path.endswith(".xlsx"):
        df = pd.read_excel(file_path)

    else:
        raise ValueError(
            "Unsupported file format. Use CSV or Excel."
        )

    # ---------------------------------------------------------
    # Standardize date column
    # ---------------------------------------------------------

    if "date" in df.columns:
        df = df.rename(
            columns={"date": "Date"}
        )

    # ---------------------------------------------------------
    # Required columns
    # ---------------------------------------------------------

    missing_columns = [
        col
        for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # ---------------------------------------------------------
    # Date validation
    # ---------------------------------------------------------

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    if df["Date"].isna().any():
        raise ValueError(
            "Invalid or missing dates found in the dataset."
        )

    # ---------------------------------------------------------
    # Duplicate date validation
    # ---------------------------------------------------------

    if df["Date"].duplicated().any():
        duplicate_dates = (
            df.loc[
                df["Date"].duplicated(),
                "Date"
            ]
            .astype(str)
            .tolist()
        )

        raise ValueError(
            f"Duplicate dates found: {duplicate_dates[:10]}"
        )

    # ---------------------------------------------------------
    # Numeric validation
    # ---------------------------------------------------------

    numeric_columns = [
        "orders",
        "revenue",
        "avg_order_value",
        "avg_delivery_delay_days",
        "late_delivery_rate"
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        # avg_delivery_delay_days can legitimately be missing
        # when no delivered orders exist for that date.
        if column != "avg_delivery_delay_days":
            if df[column].isna().any():
                raise ValueError(
                    f"Missing or invalid numeric values found "
                    f"in column '{column}'."
                )

    # ---------------------------------------------------------
    # Business-rule validation
    # ---------------------------------------------------------

    if (df["orders"] < 0).any():
        raise ValueError(
            "Orders cannot be negative."
        )

    if (df["revenue"] < 0).any():
        raise ValueError(
            "Revenue cannot be negative."
        )

    if (df["avg_order_value"] < 0).any():
        raise ValueError(
            "Average order value cannot be negative."
        )

    if (
        (df["late_delivery_rate"] < 0)
        | (df["late_delivery_rate"] > 1)
    ).any():
        raise ValueError(
            "late_delivery_rate must be between 0 and 1."
        )

    # ---------------------------------------------------------
    # Sort chronologically
    # ---------------------------------------------------------

    df = (
        df
        .sort_values("Date")
        .reset_index(drop=True)
    )

    return df