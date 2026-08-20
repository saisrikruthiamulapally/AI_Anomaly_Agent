import csv
import os
from datetime import datetime


def log_alert(anomalies, email_sent):
    """
    Append a record of the current anomaly alert to the alert log.
    """

    log_dir = "logs"
    log_file = os.path.join(log_dir, "alert_log.csv")

    os.makedirs(log_dir, exist_ok=True)

    critical = anomalies[
        anomalies["Severity"].astype(str).str.strip().str.lower()
        == "critical"
    ].copy()

    if critical.empty:
        return

    critical["Absolute_Z"] = critical["Z_Score"].abs()

    top_anomaly = critical.loc[
        critical["Absolute_Z"].idxmax()
    ]

    row = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "critical_count": len(critical),
        "top_metric": top_anomaly["Metric"],
        "top_date": str(top_anomaly["Date"]),
        "top_value": top_anomaly["Value"],
        "top_z_score": top_anomaly["Z_Score"],
        "top_direction": top_anomaly["Direction"],
        "email_sent": email_sent
    }

    file_exists = os.path.exists(log_file)

    with open(
        log_file,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=row.keys()
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow(row)

    print("\nAlert logged successfully.")
    print(f"Saved to: {log_file}")