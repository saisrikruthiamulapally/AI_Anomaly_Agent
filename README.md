# AI Anomaly Agent

An end-to-end business monitoring system that detects unusual changes in operational metrics, explains the findings in business language, generates reports, sends automated email alerts, and provides a Power BI dashboard for monitoring.

Instead of producing a one-time exploratory analysis, this project acts as a lightweight **analytics watcher**: it automatically evaluates business metrics against recent historical behavior and highlights unusual movements that may require investigation.

---

## Problem Statement

Business teams often rely on spreadsheets and manually reviewed reports to identify unusual changes in revenue, order volume, customer behavior, and delivery performance.

This creates a simple problem:

> **Important changes may be discovered only after someone manually checks the data.**

The AI Anomaly Agent automates that monitoring process.

It:

* builds daily operational metrics from raw e-commerce data
* validates the resulting data
* detects statistically unusual metric movements
* classifies anomaly severity
* identifies dates where multiple metrics move unusually
* generates a business-oriented interpretation using a local LLM
* writes structured reports
* sends automated email alerts for critical anomalies
* maintains an alert history
* provides a Power BI monitoring dashboard

---

## What the Project Does

```text
Raw Olist Data
      ↓
Metric Engineering
      ↓
Data Validation
      ↓
Historical Baseline
      ↓
Rolling Z-Score Detection
      ↓
Anomaly Severity Classification
      ↓
Cross-Metric Intelligence
      ↓
AI Business Interpretation
      ↓
Reports + Email Alerts + Alert Log
      ↓
Power BI Dashboard
```

The design deliberately separates **deterministic analytics** from **AI interpretation**.

Python remains the source of truth for anomaly dates, values, Z-scores, directions, and severity.

The AI layer is responsible for turning verified evidence into readable business language.

---

## Dataset

The project uses the **Brazilian E-Commerce Public Dataset by Olist**, a real-world e-commerce dataset containing order, payment, review, product, seller, customer, and delivery-related information.

The raw Olist files are used locally for metric engineering but are intentionally excluded from the GitHub repository to keep the repository lightweight and focused on the application code.

The project transforms the raw datasets into daily operational metrics.

### Final Daily Metrics

| Metric                    | Description                                                    |
| ------------------------- | -------------------------------------------------------------- |
| `orders`                  | Number of unique orders                                        |
| `revenue`                 | Total payment value associated with orders                     |
| `avg_order_value`         | Average revenue per order                                      |
| `avg_delivery_delay_days` | Average difference between actual and estimated delivery dates |
| `late_delivery_rate`      | Share of orders delivered after the estimated delivery date    |

---

## Anomaly Detection

The anomaly detector uses a **historical rolling baseline**.

For each metric, the current observation is compared only with previous valid observations.

### Detection Process

```text
Current Observation
       ↓
Previous 7 Valid Observations
       ↓
Rolling Mean + Standard Deviation
       ↓
Z-Score
       ↓
Absolute Z-Score Threshold
       ↓
Anomaly
```

The detector does not include the current value in its own baseline, which prevents the observation being evaluated from contaminating its historical reference.

### Severity

| Absolute Z-Score | Severity |
| ---------------: | -------- |
|          `> 2.5` | Low      |
|           `>= 3` | Warning  |
|           `>= 5` | Critical |

The exact calculation and classification are performed deterministically in Python.

### Robustness Features

The detector also:

* requires sufficient historical observations before scoring
* ignores invalid or missing current observations
* excludes missing values from historical baseline calculations
* avoids treating missing delivery information as zero
* safely handles zero-variation historical windows
* validates required columns and input types
* keeps the detection window and thresholds configurable

---

## Anomaly Intelligence

After anomalies are detected, a deterministic intelligence layer extracts additional structure from the results.

It identifies:

### Critical Anomalies

The highest-priority anomalies requiring attention.

### Important Warnings

Strong but lower-severity unusual movements.

### Most Extreme Anomalies

The observations with the largest absolute Z-scores.

### Same-Date Multi-Metric Anomalies

Dates where multiple business metrics behave unusually at the same time.

This allows the system to move beyond isolated anomaly detection and identify potentially meaningful operational patterns.

---

## AI Business Interpretation

The project uses **Ollama with a local Llama model** for natural-language interpretation.

The AI does **not** calculate the anomaly statistics.

Instead:

```text
Python
  ↓
Verified anomaly evidence
  ↓
Local LLM
  ↓
Business interpretation
```

The AI prompt is designed to:

* use only verified anomaly evidence
* avoid inventing causes
* avoid unsupported business claims
* avoid claiming causation
* distinguish statistical unusualness from business impact
* describe same-date movements without assuming one metric caused another
* frame uncertain implications cautiously

This separation helps keep numerical analytics deterministic while using AI where it adds value: interpretation and communication.

---

## Automated Email Alerts

Critical anomalies trigger an automated Gmail alert through SMTP.

The alert system:

* sends the notification to the configured recipient
* sends only Critical anomalies to the alerting layer
* reports that a critical anomaly was detected
* records successful alerts
* maintains an alert history in CSV format

Credentials are loaded from environment variables and are never committed to GitHub.

---

## Alert Logging

Successful alert activity is recorded in:

```text
logs/alert_log.csv
```

This provides a lightweight historical record of alert delivery.

---

## Generated Outputs

The pipeline generates the following artifacts.

### Daily Metrics

```text
data/daily_metrics.csv
```

Daily operational metrics used by the monitoring system.

### Anomaly Report

```text
reports/anomaly_report.csv
```

Structured anomaly results including:

* date
* metric
* value
* Z-score
* direction
* severity

### AI Business Analysis

```text
reports/ai_business_analysis.txt
```

Business-oriented interpretation generated from verified anomaly evidence.

### Alert History

```text
logs/alert_log.csv
```

History of successfully processed critical anomaly alerts.

---

## Power BI Dashboard

The Power BI layer provides an interactive business monitoring view built from the generated metrics and anomaly outputs.

The dashboard is designed around the questions a business user would actually ask:

* How many anomalies were detected?
* How many are critical?
* Which metrics are generating the most anomalies?
* Where are the strongest unusual movements?
* How are the major business metrics changing over time?
* Which dates require investigation?

### Dashboard Sections

#### KPI Summary

* Total anomalies
* Critical anomalies
* Warning anomalies
* Low anomalies

#### Business Trends

* Revenue trend
* Orders trend
* Average order value trend

#### Anomaly Monitoring

* Anomalies by metric
* Anomalies by severity
* Anomaly timeline
* Top critical anomalies

#### Detailed Anomaly Table

```text
Date | Metric | Value | Z-Score | Direction | Severity
```

The dashboard complements the automated monitoring pipeline by giving users an interactive way to explore the evidence behind detected anomalies.

### Dashboard Files

```text
powerbi/
├── AI_Anomaly_Dashboard.pbix
└── screenshots/
    ├── dashboard_overview.png
    └── anomaly_detail.png
```

---

## Project Structure

```text
AI_Anomaly_Agent/
│
├── README.md
├── LICENSE
├── .gitignore
│
├── build_metrics.py
├── run_agent.py
│
├── src/
│   ├── ai_explainer.py
│   ├── alert_logger.py
│   ├── anomaly_detector.py
│   ├── anomaly_intelligence.py
│   ├── data_loader.py
│   ├── email_alert.py
│   └── main.py
│
├── data/
│   └── daily_metrics.csv
│
├── reports/
│   ├── anomaly_report.csv
│   └── ai_business_analysis.txt
│
├── logs/
│   └── alert_log.csv
│
└── powerbi/
    ├── AI_Anomaly_Dashboard.pbix
    └── screenshots/
```

The raw Olist dataset under `data/dataolist/` is intentionally excluded through `.gitignore`.

---

## Running the Project

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd AI_Anomaly_Agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate it

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file containing the required credentials and configuration values.

Example:

```text
OPENAI_API_KEY=your_key_here

EMAIL_SENDER=your_email@gmail.com
EMAIL_PASSWORD=your_google_app_password
EMAIL_RECEIVER=your_email@gmail.com
```

Never commit `.env` to GitHub.

### 6. Prepare the Olist data

Place the required Olist CSV files in:

```text
data/dataolist/
```

This folder is intentionally ignored by Git.

### 7. Run the complete pipeline

```bash
python run_agent.py
```

The pipeline will:

1. build daily operational metrics
2. validate the data
3. detect anomalies
4. generate anomaly intelligence
5. generate AI business interpretation
6. save reports
7. send critical email alerts
8. update the alert log

---

## Example Final Run

The finalized pipeline was successfully tested on the Olist-derived daily metrics dataset.

Example run:

```text
Loaded 634 rows of business data.

Total anomalies: 212
Critical anomalies: 29
Warning anomalies: 99
Low anomalies: 84
```

The pipeline successfully generated:

```text
reports/anomaly_report.csv
reports/ai_business_analysis.txt
logs/alert_log.csv
```

and successfully delivered the configured Critical anomaly email alert.

---

## Why This Project Is Different From a Standard EDA Notebook

A traditional EDA project answers:

> What happened in the data?

This project goes one step further:

> **What looks unusual, how serious is it, what else changed at the same time, and who should be notified?**

The difference is the transition from **static analysis to automated monitoring**.

The project combines:

* data engineering
* statistical analysis
* business intelligence
* natural-language generation
* automation
* alerting
* dashboarding

into one end-to-end workflow.

---

## Design Principles

### Python Is the Source of Truth

All numerical anomaly facts are generated deterministically.

### AI Is Used for Interpretation

The language model does not rewrite statistical evidence or calculate anomaly scores.

### Evidence Before Explanation

The system identifies and verifies anomalies before generating business commentary.

### Automation Over Manual Checking

The complete workflow can be executed through a single pipeline rather than requiring a notebook to be opened manually.

### Simplicity Over Unnecessary Complexity

The anomaly detector uses an interpretable rolling statistical baseline rather than a complex model that would be difficult to justify for this use case.

---

## Limitations

This project is intentionally designed as a portfolio-scale monitoring system rather than a production enterprise platform.

Current limitations include:

* the anomaly detector does not explicitly model seasonality
* the rolling baseline is designed for short-term historical comparison
* anomaly labels are not based on a human-labeled ground-truth dataset
* business root causes cannot be established from the available metrics alone
* alert delivery depends on Gmail SMTP configuration
* the system currently runs as a batch pipeline rather than a continuously scheduled service

These limitations are explicit and provide clear opportunities for future development.

---

## Future Improvements

Potential future extensions include:

* seasonality-aware anomaly detection
* change-point detection
* adaptive thresholds
* anomaly validation against labeled historical incidents
* scheduled execution
* automated Power BI refresh
* deployment as an API or background service
* Slack or Teams notifications
* database-backed alert history
* anomaly feedback loops for threshold tuning

---

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

## Author

**Sai Srikruthi**

Built as an end-to-end data analytics and AI automation portfolio project.
