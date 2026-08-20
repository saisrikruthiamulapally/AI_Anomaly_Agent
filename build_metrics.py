import pandas as pd
import glob
import os


# --------------------------------------------------
# 1. Find the Olist dataset files
# --------------------------------------------------

files = glob.glob("data/**/*.csv", recursive=True)


def find_file(filename):
    matches = [
        f for f in files
        if os.path.basename(f) == filename
    ]

    if not matches:
        raise FileNotFoundError(
            f"Could not find {filename}"
        )

    return matches[0]


orders_file = find_file("olist_orders_dataset.csv")
payments_file = find_file("olist_order_payments_dataset.csv")


# --------------------------------------------------
# 2. Load the datasets
# --------------------------------------------------

orders = pd.read_csv(orders_file)
payments = pd.read_csv(payments_file)


# --------------------------------------------------
# 3. Convert timestamps
# --------------------------------------------------

orders["order_purchase_timestamp"] = pd.to_datetime(
    orders["order_purchase_timestamp"],
    errors="coerce"
)

orders["order_delivered_customer_date"] = pd.to_datetime(
    orders["order_delivered_customer_date"],
    errors="coerce"
)

orders["order_estimated_delivery_date"] = pd.to_datetime(
    orders["order_estimated_delivery_date"],
    errors="coerce"
)


# --------------------------------------------------
# 4. Create delivery-delay information
# --------------------------------------------------

orders["delivery_delay_days"] = (
    orders["order_delivered_customer_date"]
    - orders["order_estimated_delivery_date"]
).dt.total_seconds() / (60 * 60 * 24)


# An order is late only when it has a delivery date
# and that delivery happened after the estimate.
orders["is_late"] = (
    orders["order_delivered_customer_date"].notna()
    & (orders["delivery_delay_days"] > 0)
)


# --------------------------------------------------
# 5. Aggregate payments by order
# --------------------------------------------------

order_revenue = (
    payments
    .groupby("order_id")["payment_value"]
    .sum()
    .reset_index()
)

order_revenue.rename(
    columns={
        "payment_value": "revenue"
    },
    inplace=True
)


# --------------------------------------------------
# 6. Merge revenue with orders
# --------------------------------------------------

orders = orders.merge(
    order_revenue,
    on="order_id",
    how="left"
)

orders["revenue"] = orders["revenue"].fillna(0)


# --------------------------------------------------
# 7. Create date field
# --------------------------------------------------

orders["date"] = (
    orders["order_purchase_timestamp"]
    .dt.date
)


# --------------------------------------------------
# 8. Create daily operational metrics
# --------------------------------------------------

daily_metrics = (
    orders
    .groupby("date")
    .agg(
        orders=("order_id", "nunique"),
        revenue=("revenue", "sum"),
        avg_order_value=("revenue", "mean"),
        delivered_orders=(
            "order_delivered_customer_date",
            lambda x: x.notna().sum()
        ),
        late_orders=("is_late", "sum"),
        avg_delivery_delay_days=(
            "delivery_delay_days",
            "mean"
        )
    )
    .reset_index()
)


# --------------------------------------------------
# 9. Calculate late-delivery rate
# --------------------------------------------------

daily_metrics["late_delivery_rate"] = (
    daily_metrics["late_orders"]
    / daily_metrics["delivered_orders"]
)

daily_metrics["late_delivery_rate"] = (
    daily_metrics["late_delivery_rate"]
    .fillna(0)
)


# --------------------------------------------------
# 10. Keep only the metrics used by the anomaly engine
# --------------------------------------------------

daily_metrics = daily_metrics[
    [
        "date",
        "orders",
        "revenue",
        "avg_order_value",
        "avg_delivery_delay_days",
        "late_delivery_rate"
    ]
]


# --------------------------------------------------
# 11. Sort chronologically
# --------------------------------------------------

daily_metrics = daily_metrics.sort_values(
    "date"
).reset_index(drop=True)


# --------------------------------------------------
# 12. Round numeric values
# --------------------------------------------------

numeric_columns = [
    "orders",
    "revenue",
    "avg_order_value",
    "avg_delivery_delay_days",
    "late_delivery_rate"
]

daily_metrics[numeric_columns] = (
    daily_metrics[numeric_columns].round(4)
)


# --------------------------------------------------
# 13. Save operational metrics
# --------------------------------------------------

output_file = "data/daily_metrics.csv"

daily_metrics.to_csv(
    output_file,
    index=False
)


# --------------------------------------------------
# 14. Display results
# --------------------------------------------------

print("\nDaily operational metrics created successfully!")
print(f"Rows: {len(daily_metrics)}")
print(f"Saved to: {output_file}")

print("\nColumns:")
print(list(daily_metrics.columns))

print("\nFirst 5 rows:")
print(daily_metrics.head())