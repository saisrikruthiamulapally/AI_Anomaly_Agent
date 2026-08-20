from data_loader import load_data
from anomaly_detector import detect_anomalies
from anomaly_intelligence import build_anomaly_intelligence
from ai_explainer import explain_anomalies
from email_alert import send_anomaly_email
from alert_logger import log_alert


# ---------------------------------------------------------
# 1. Load processed business metrics
# ---------------------------------------------------------

df = load_data("data/daily_metrics.csv")

print(f"Loaded {len(df)} rows of business data.")


# ---------------------------------------------------------
# 2. Detect anomalies
# ---------------------------------------------------------

anomalies = detect_anomalies(df)

print("\n========== ANOMALY REPORT ==========\n")

if anomalies.empty:

    print("No anomalies detected.")

else:

    print(anomalies.to_string(index=False))

    anomalies.to_csv(
        "reports/anomaly_report.csv",
        index=False
    )

    print("\nReport saved to:")
    print("reports/anomaly_report.csv")


    # -----------------------------------------------------
    # 3. Build deterministic anomaly intelligence
    # -----------------------------------------------------

    intelligence = build_anomaly_intelligence(anomalies)

    print("\n========== ANOMALY INTELLIGENCE ==========\n")

    total_anomalies = intelligence["total_anomalies"]

    critical_anomalies = intelligence["critical_anomalies"]

    warning_anomalies = intelligence["warning_anomalies"]

    low_anomalies = anomalies[
        anomalies["Severity"]
        .astype(str)
        .str.strip()
        .str.lower()
        == "low"
    ]

    print(
        f"Total anomalies: {total_anomalies}"
    )

    print(
        f"Critical anomalies: {len(critical_anomalies)}"
    )

    print(
        f"Warning anomalies: {len(warning_anomalies)}"
    )

    print(
        f"Low anomalies: {len(low_anomalies)}"
    )

    # -----------------------------------------------------
    # Top extreme anomalies
    # -----------------------------------------------------

    print("\nTop extreme anomalies:")

    extreme = intelligence["most_extreme"]

    if extreme.empty:

        print("None detected.")

    else:

        print(
            extreme[
                [
                    "Date",
                    "Metric",
                    "Value",
                    "Z_Score",
                    "Direction",
                    "Severity"
                ]
            ].to_string(index=False)
        )

    # -----------------------------------------------------
    # Same-date multi-metric anomalies
    # -----------------------------------------------------

    print("\nSame-date multi-metric anomalies:")

    same_date = intelligence["same_date_relationships"]

    if same_date.empty:

        print("None detected.")

    else:

        print(
            same_date[
                [
                    "Date",
                    "Metric",
                    "Value",
                    "Z_Score",
                    "Direction",
                    "Severity"
                ]
            ].to_string(index=False)
        )


    # -----------------------------------------------------
    # 4. Generate AI business explanation
    # -----------------------------------------------------

    print("\n========== AI BUSINESS ANALYSIS ==========\n")

    explanation = explain_anomalies(
        anomalies,
        intelligence
    )

    print(explanation)

    with open(
        "reports/ai_business_analysis.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write(explanation)

    print("\nAI analysis saved to:")
    print("reports/ai_business_analysis.txt")


    # -----------------------------------------------------
    # 5. Send email ONLY for Critical anomalies
    # -----------------------------------------------------

    print("\n========== EMAIL ALERT ==========\n")

    critical_anomalies = anomalies[
        anomalies["Severity"]
        .astype(str)
        .str.strip()
        .str.lower()
        == "critical"
    ]

    if critical_anomalies.empty:

        email_sent = False

        print(
            "No Critical anomalies detected. "
            "Email alert not required."
        )

    else:

        email_sent = send_anomaly_email(
            critical_anomalies,
            explanation
        )

        if email_sent:

            print(
                "Critical anomaly alert delivered successfully."
            )

        else:

            print(
                "Critical anomaly email could not be delivered."
            )


    # -----------------------------------------------------
    # 6. Log alert history
    # -----------------------------------------------------

    log_alert(
        critical_anomalies,
        email_sent
    )


