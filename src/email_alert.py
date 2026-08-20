import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv


load_dotenv()


def send_anomaly_email(anomalies, report_text):
    """Send an email alert when Critical anomalies are detected."""

    sender = os.getenv("EMAIL_SENDER")
    password = os.getenv("EMAIL_PASSWORD")
    receiver = os.getenv("EMAIL_RECEIVER")

    if not sender or not password or not receiver:
        raise ValueError(
            "Missing email configuration. Check "
            "EMAIL_SENDER, EMAIL_PASSWORD, and EMAIL_RECEIVER in .env."
        )

    critical = anomalies[
        anomalies["Severity"].astype(str).str.strip().str.lower()
        == "critical"
    ].copy()

    if critical.empty:
        print("\nNo Critical anomalies detected. Email alert not sent.")
        return False

    critical["Absolute_Z"] = critical["Z_Score"].abs()

    top_anomaly = critical.loc[
        critical["Absolute_Z"].idxmax()
    ]

    message = EmailMessage()

    message["Subject"] = (
        f"AI Anomaly Alert - "
        f"{len(critical)} Critical Anomalies Detected"
    )
    message["From"] = sender
    message["To"] = receiver

    body = f"""
AI ANOMALY AGENT ALERT

Critical anomalies detected: {len(critical)}

Top anomaly:
Date: {top_anomaly['Date']}
Metric: {top_anomaly['Metric']}
Value: {top_anomaly['Value']}
Z-score: {top_anomaly['Z_Score']}
Direction: {top_anomaly['Direction']}

The anomaly detection system identified statistically
unusual business activity that may warrant investigation.

==================================================

{report_text}
"""

    message.set_content(body)

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(sender, password)
        server.send_message(message)

    print("\nEmail alert sent successfully.")
    print(f"Sent to: {receiver}")

    return True