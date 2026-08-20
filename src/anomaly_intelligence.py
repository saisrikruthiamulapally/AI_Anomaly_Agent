import pandas as pd


def build_anomaly_intelligence(anomalies):
    """
    Analyze already-detected anomalies using deterministic rules.

    This layer does NOT use AI.
    It extracts factual patterns from the anomaly dataframe
    before the data is passed to the AI explainer.
    """

    if anomalies.empty:
        return {
            "total_anomalies": 0,
            "critical_anomalies": pd.DataFrame(),
            "warning_anomalies": pd.DataFrame(),
            "most_extreme": pd.DataFrame(),
            "metric_summary": pd.DataFrame(),
            "same_date_relationships": pd.DataFrame()
        }

    data = anomalies.copy()

    # Make sure dates are consistently formatted
    data["Date"] = pd.to_datetime(data["Date"])

    # ---------------------------------------------------------
    # 1. CRITICAL ANOMALIES
    # ---------------------------------------------------------

    critical = (
        data[data["Severity"] == "Critical"]
        .copy()
        .sort_values(
            by="Z_Score",
            key=lambda x: x.abs(),
            ascending=False
        )
    )

    # ---------------------------------------------------------
    # 2. WARNING ANOMALIES
    # ---------------------------------------------------------

    warnings = (
        data[data["Severity"] == "Warning"]
        .copy()
        .sort_values(
            by="Z_Score",
            key=lambda x: x.abs(),
            ascending=False
        )
    )

    # ---------------------------------------------------------
    # 3. MOST EXTREME ANOMALIES
    # ---------------------------------------------------------

    most_extreme = (
        data.assign(
            Absolute_Z_Score=data["Z_Score"].abs()
        )
        .sort_values(
            "Absolute_Z_Score",
            ascending=False
        )
        .head(10)
        .drop(columns=["Absolute_Z_Score"])
    )

    # ---------------------------------------------------------
    # 4. METRIC-LEVEL SUMMARY
    # ---------------------------------------------------------

    metric_summary = (
        data.groupby("Metric")
        .agg(
            Total_Anomalies=("Metric", "size"),
            Critical=("Severity", lambda x: (x == "Critical").sum()),
            Warning=("Severity", lambda x: (x == "Warning").sum()),
            Low=("Severity", lambda x: (x == "Low").sum()),
            Increases=("Direction", lambda x: (x == "Increase").sum()),
            Decreases=("Direction", lambda x: (x == "Decrease").sum()),
            Maximum_Absolute_Z=("Z_Score", lambda x: x.abs().max())
        )
        .reset_index()
        .sort_values(
            "Maximum_Absolute_Z",
            ascending=False
        )
    )

    # ---------------------------------------------------------
    # 5. SAME-DATE MULTI-METRIC ANOMALIES
    # ---------------------------------------------------------

    date_counts = (
        data.groupby("Date")["Metric"]
        .nunique()
        .reset_index(name="Metric_Count")
    )

    multi_metric_dates = date_counts[
        date_counts["Metric_Count"] >= 2
    ]

    same_date_relationships = data.merge(
        multi_metric_dates[["Date"]],
        on="Date",
        how="inner"
    ).sort_values(["Date", "Metric"])

    # ---------------------------------------------------------
    # 6. RETURN STRUCTURED INTELLIGENCE
    # ---------------------------------------------------------

    return {
        "total_anomalies": len(data),
        "critical_anomalies": critical,
        "warning_anomalies": warnings,
        "most_extreme": most_extreme,
        "metric_summary": metric_summary,
        "same_date_relationships": same_date_relationships
    }