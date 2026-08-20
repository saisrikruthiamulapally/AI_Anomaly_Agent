import pandas as pd
import ollama


# ---------------------------------------------------------
# Metric definitions used for grounded interpretation
# ---------------------------------------------------------

METRIC_DEFINITIONS = {
    "orders": (
        "number of unique orders recorded on the date"
    ),
    "revenue": (
        "total payment value recorded for orders on the date"
    ),
    "avg_order_value": (
        "average revenue per order on the date"
    ),
    "avg_delivery_delay_days": (
        "average difference in days between actual delivery "
        "and estimated delivery; negative values mean delivery "
        "occurred before the estimated date, while positive "
        "values mean delivery occurred after the estimated date"
    ),
    "late_delivery_rate": (
        "share of delivered orders that were delivered after "
        "the estimated delivery date"
    ),
}


def _format_records(df):
    """Format anomaly records deterministically."""

    if df.empty:
        return "None"

    lines = []

    for _, row in df.iterrows():
        lines.append(
            f"- Date: {row['Date']}\n"
            f"  Metric: {row['Metric']}\n"
            f"  Value: {row['Value']}\n"
            f"  Z-score: {row['Z_Score']}\n"
            f"  Direction: {row['Direction']}\n"
            f"  Severity: {row['Severity']}"
        )

    return "\n".join(lines)


def _format_same_date_relationships(df):
    """Format same-date multi-metric anomalies."""

    if df.empty:
        return "No dates had anomalies in multiple metrics."

    lines = []

    for date, group in df.groupby("Date"):
        lines.append(f"- {date}")

        for _, row in group.iterrows():
            lines.append(
                f"    {row['Metric']}: "
                f"Value={row['Value']}, "
                f"Z-score={row['Z_Score']}, "
                f"Direction={row['Direction']}, "
                f"Severity={row['Severity']}"
            )

    return "\n".join(lines)


def _build_grounded_implications(anomalies):
    """
    Create business implications using only known metric definitions
    and observed anomaly direction.

    No AI is used here.
    """

    implications = []

    for _, row in anomalies.iterrows():

        metric = row["Metric"]
        direction = row["Direction"]

        definition = METRIC_DEFINITIONS.get(
            metric,
            "business metric"
        )

        if direction == "Increase":
            movement = "unusually high"
        else:
            movement = "unusually low"

        implications.append(
            f"- {metric} was {movement} on {row['Date']} "
            f"(Value={row['Value']}, Z-score={row['Z_Score']}). "
            f"This may warrant investigation because the "
            f"observed value was statistically unusual relative "
            f"to its recent baseline. Metric definition: {definition}."
        )

    return "\n".join(implications)


def _build_investigation_actions(intelligence):
    """
    Generate deterministic investigation actions.
    """

    actions = [
        "1. Investigate the underlying records for the most extreme anomalies.",
        "2. Compare Critical anomalies with the metric's recent baseline and surrounding observations.",
        "3. Review dates where multiple metrics were anomalous simultaneously.",
        "4. Review metrics that repeatedly generate Warning or Critical anomalies.",
        "5. Validate unusual observations against the underlying order and delivery records."
    ]

    return "\n".join(actions)


def explain_anomalies(anomalies, intelligence):
    """
    Generate a grounded business anomaly report.

    Python owns all factual analysis and initial business implications.
    Ollama only rewrites the verified evidence into concise business language.
    """

    if anomalies.empty:
        return "No significant anomalies were detected in the business data."

    critical = intelligence["critical_anomalies"]
    warnings = intelligence["warning_anomalies"]
    extreme = intelligence["most_extreme"]
    same_date = intelligence["same_date_relationships"]

    total_anomalies = intelligence["total_anomalies"]

    critical_count = len(critical)
    warning_count = len(warnings)

    low_count = len(
        anomalies[
            anomalies["Severity"].astype(str).str.lower() == "low"
        ]
    )

    increase_count = len(
        anomalies[
            anomalies["Direction"].astype(str).str.lower() == "increase"
        ]
    )

    decrease_count = len(
        anomalies[
            anomalies["Direction"].astype(str).str.lower() == "decrease"
        ]
    )

    # ---------------------------------------------------------
    # Deterministic factual sections
    # ---------------------------------------------------------

    critical_section = _format_records(critical)

    warning_section = _format_records(
        warnings.head(10)
    )

    extreme_section = _format_records(
        extreme
    )

    same_date_section = _format_same_date_relationships(
        same_date
    )

    # ---------------------------------------------------------
    # Deterministic grounded interpretation
    #
    # Use Critical + strong Warning anomalies only.
    # ---------------------------------------------------------

    interpretation_anomalies = pd.concat(
        [
            critical,
            warnings.head(5)
        ],
        ignore_index=True
    )

    grounded_implications = _build_grounded_implications(
        interpretation_anomalies
    )

    grounded_actions = _build_investigation_actions(
        intelligence
    )

    # ---------------------------------------------------------
    # LLM POLISHING ONLY
    # ---------------------------------------------------------

    prompt = f"""
You are a senior business analyst.

Python has already determined all facts and created the business
implications below.

Your ONLY task is to rewrite them into concise, professional
business language.

You MUST preserve the meaning exactly.

Do NOT add any new causes, events, explanations, percentages,
relationships, or facts.

Do NOT mention:
- promotions
- pricing changes
- holidays
- campaigns
- customer behavior
- supply-chain failures
- technical failures
- operational incidents

unless they already appear in the provided evidence.

Do NOT convert Z-scores into percentages or business quantities.

Do NOT claim causation.

Use cautious wording such as:
"may warrant investigation"
"could indicate"
"could be associated with"

========================================================
VERIFIED GROUNDED IMPLICATIONS
========================================================

{grounded_implications}

========================================================
VERIFIED INVESTIGATION ACTIONS
========================================================

{grounded_actions}

========================================================
OUTPUT
========================================================

Write exactly:

## POSSIBLE BUSINESS IMPLICATIONS

Rewrite the verified implications into a concise business
summary without adding new information.

## RECOMMENDED INVESTIGATION ACTIONS

Rewrite the verified investigation actions professionally.
Do not add new actions or assumptions.
"""

    response = ollama.chat(
        model="llama3.2",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a strict evidence-grounded business "
                    "writer. Never add unsupported facts."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        options={
            "temperature": 0.0
        }
    )

    ai_interpretation = response["message"]["content"].strip()

    # ---------------------------------------------------------
    # Final report
    # ---------------------------------------------------------

    report = f"""
# AI ANOMALY BUSINESS REPORT

## VERIFIED ANOMALY SUMMARY

- Total anomalies: {total_anomalies}
- Critical anomalies: {critical_count}
- Warning anomalies: {warning_count}
- Low anomalies: {low_count}
- Increase anomalies: {increase_count}
- Decrease anomalies: {decrease_count}

## CRITICAL ANOMALIES

{critical_section}

## IMPORTANT WARNING ANOMALIES

{warning_section}

## MOST EXTREME ANOMALIES

{extreme_section}

## SAME-DATE MULTI-METRIC RELATIONSHIPS

{same_date_section}

## AI BUSINESS INTERPRETATION

{ai_interpretation}
""".strip()

    return report