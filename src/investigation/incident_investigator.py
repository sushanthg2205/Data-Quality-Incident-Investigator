
import json
from collections import Counter
from pathlib import Path

ROOT_CAUSE_RULES = {
    "CUSTOMER_DUPLICATE_ID": {
        "root_cause": "Multiple customer records share the same customer ID.",
        "impact": "Customer records may be incorrectly merged or associated.",
        "recommendation": (
        "Investigate duplicate transactions and enforce transaction ID uniqueness."
),        "priority": "HIGH",
    },
    "CUSTOMER_INVALID_PHONE": {
        "root_cause": "Customer phone number does not follow the expected 10-digit format.",
        "impact": "Customer communication and contact verification may fail.",
        "recommendation": "Validate phone numbers during ingestion and correct invalid values.",
        "priority": "MEDIUM",
    },
    "CUSTOMER_MISSING_EMAIL": {
        "root_cause": "Customer email information was not provided.",
        "impact": "Customer communication and email-based workflows may fail.",
        "recommendation": (
           "Request missing email information and enforce required-field validation."
),
        "priority": "MEDIUM",
    },
    "ORDER_DUPLICATE_ID": {
        "root_cause": "Multiple order records share the same order ID.",
        "impact": "Orders may be double-counted or processed incorrectly.",
        "recommendation": "Investigate duplicate orders and enforce unique order IDs.",
        "priority": "HIGH",
    },
    "ORDER_INVALID_AMOUNT": {
        "root_cause": "Order amount is zero or negative.",
        "impact": "Revenue calculations and financial reports may become inaccurate.",
        "recommendation": "Validate order amounts and investigate the source transaction.",
        "priority": "HIGH",
    },
    "ORDER_INVALID_STATUS": {
        "root_cause": "Order status contains a value outside the approved status list.",
        "impact": "Order tracking and operational reporting may become inconsistent.",
        "recommendation": "Use an approved status mapping and reject unsupported values.",
        "priority": "MEDIUM",
    },
    "ORDER_MISSING_CUSTOMER_ID": {
        "root_cause": "Order record does not contain a customer ID.",
        "impact": "Customer-order relationships and customer analytics may be incomplete.",
        "recommendation": "Recover the customer reference and validate referential integrity.",
        "priority": "HIGH",
    },
    "SALES_DUPLICATE_TRANSACTION_ID": {
        "root_cause": "Multiple sales records share the same transaction ID.",
        "impact": "Sales totals may be overstated because of duplicate transactions.",
        "recommendation": (
            "Investigate duplicate transactions and enforce transaction ID uniqueness."
        ),
        "priority": "HIGH",
    },
    "SALES_INVALID_DATE": {
        "root_cause": "Sales date cannot be interpreted as a valid date.",
        "impact": "Time-based sales reports and trend analysis may be inaccurate.",
        "recommendation": "Correct the date format and validate dates during ingestion.",
        "priority": "MEDIUM",
    },
    "SALES_MISSING_PRODUCT": {
        "root_cause": "Sales transaction does not contain product information.",
        "impact": "Product-level sales analysis may be incomplete.",
        "recommendation": "Recover product information from the source transaction.",
        "priority": "HIGH",
    },
    "SALES_MISSING_SALES_AMOUNT": {
        "root_cause": "Sales transaction is missing its sales amount.",
        "impact": "Revenue calculations and financial reporting may be incomplete.",
        "recommendation": "Recover the transaction amount from the source system.",
        "priority": "HIGH",
    },
}


def investigate_incident(incident):
    rule_id = incident["rule_id"]

    investigation = ROOT_CAUSE_RULES.get(
        rule_id,
        {
            "root_cause": "No predefined root cause mapping is available.",
            "impact": "The data quality issue may affect downstream processing.",
            "recommendation": "Review the affected record and investigate its source.",
            "priority": "MEDIUM",
        },
    )

    return {
        **incident,
        **investigation,
        "investigation_method": "RULE_BASED",
        "investigation_status": "INVESTIGATED",
    }


def investigate_report():
    input_path = Path("reports/incident_report.json")

    if not input_path.exists():
        raise FileNotFoundError(
            "Incident report not found. Run the quality engine first."
        )

    with input_path.open(encoding="utf-8") as file:
        report = json.load(file)

    investigated_incidents = [
        investigate_incident(incident)
        for incident in report["incidents"]
    ]

    priority_summary = Counter(
        incident["priority"]
        for incident in investigated_incidents
    )

    investigated_report = {
        **report,
        "investigation_method": "RULE_BASED",
        "investigation_summary": {
            "investigated_incidents": len(investigated_incidents),
            "priority_summary": dict(priority_summary),
        },
        "incidents": investigated_incidents,
    }

    output_path = Path(
        "reports/investigated_incident_report.json"
    )

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            investigated_report,
            file,
            indent=4,
            ensure_ascii=False,
        )

    print("=" * 60)
    print("DATA QUALITY INCIDENT INVESTIGATION")
    print("=" * 60)

    print(f"\nTotal incidents investigated: {len(investigated_incidents)}")

    print("\nPRIORITY SUMMARY")

    for priority, count in sorted(priority_summary.items()):
        print(f"{priority}: {count}")

    print("\nSAMPLE INVESTIGATIONS")

    for incident in investigated_incidents[:5]:
        print(f"\nRule: {incident['rule_id']}")
        print(f"Record: {incident['record_id']}")
        print(f"Root cause: {incident['root_cause']}")
        print(f"Impact: {incident['impact']}")
        print(f"Recommendation: {incident['recommendation']}")

    print(f"\nInvestigated report saved: {output_path}")
    print("\nINCIDENT INVESTIGATION COMPLETED")


if __name__ == "__main__":
    investigate_report()
