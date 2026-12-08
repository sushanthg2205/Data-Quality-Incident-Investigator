
import json
from collections import Counter
from pathlib import Path

import pandas as pd

from src.validation.customer_validator import validate_customers
from src.validation.order_validator import validate_orders
from src.validation.sales_validator import validate_sales

DATASETS = {
    "customers": {
        "path": "data/customers.csv",
        "validator": validate_customers,
    },
    "orders": {
        "path": "data/orders.csv",
        "validator": validate_orders,
    },
    "sales": {
        "path": "data/sales.csv",
        "validator": validate_sales,
    },
}


def calculate_quality_score(total_records, affected_records):
    if total_records == 0:
        return 100.0

    score = (
        (total_records - affected_records)
        / total_records
    ) * 100

    return round(score, 2)


def run_quality_engine():
    print("=" * 60)
    print("DATA QUALITY INCIDENT INVESTIGATOR")
    print("CENTRAL DATA QUALITY ENGINE")
    print("=" * 60)

    all_incidents = []
    dataset_results = {}

    total_records = 0
    total_affected_records = 0

    for dataset_name, config in DATASETS.items():
        print(f"\nPROCESSING DATASET: {dataset_name.upper()}")

        input_path = Path(config["path"])

        if not input_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {input_path}"
            )

        df = pd.read_csv(input_path)

        incidents = config["validator"](df)

        affected_rows = {
            (incident["dataset"], incident["row_number"])
            for incident in incidents
        }

        affected_count = len(affected_rows)
        record_count = len(df)

        score = calculate_quality_score(
            record_count,
            affected_count,
        )

        total_records += record_count
        total_affected_records += affected_count

        all_incidents.extend(incidents)

        dataset_results[dataset_name] = {
            "total_records": record_count,
            "affected_records": affected_count,
            "incident_count": len(incidents),
            "quality_score": score,
        }

        print(f"Records processed: {record_count}")
        print(f"Affected records: {affected_count}")
        print(f"Incidents detected: {len(incidents)}")
        print(f"Quality score: {score}%")

    # Overall quality score
    overall_score = calculate_quality_score(
        total_records,
        total_affected_records,
    )

    # Severity summary
    severity_summary = Counter(
        incident["severity"]
        for incident in all_incidents
    )

    # Rule summary
    rule_summary = Counter(
        incident["rule_id"]
        for incident in all_incidents
    )

    # Incident report
    report = {
        "project": "Data Quality Incident Investigator",
        "total_records": total_records,
        "affected_records": total_affected_records,
        "total_incidents": len(all_incidents),
        "overall_quality_score": overall_score,
        "severity_summary": dict(severity_summary),
        "rule_summary": dict(rule_summary),
        "dataset_results": dataset_results,
        "incidents": all_incidents,
    }

    # Save JSON report
    output_dir = Path("reports")
    output_dir.mkdir(exist_ok=True)

    report_path = output_dir / "incident_report.json"

    with report_path.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False,
        )

    # Final output
    print("\n" + "=" * 60)
    print("CONSOLIDATED DATA QUALITY REPORT")
    print("=" * 60)

    print(f"Total records: {total_records}")
    print(f"Affected records: {total_affected_records}")
    print(f"Total incidents: {len(all_incidents)}")
    print(f"Overall quality score: {overall_score}%")

    print("\nSEVERITY SUMMARY")

    for severity, count in sorted(severity_summary.items()):
        print(f"{severity}: {count}")

    print("\nVALIDATION RULE SUMMARY")

    for rule, count in sorted(rule_summary.items()):
        print(f"{rule}: {count}")

    print(f"\nIncident report saved: {report_path}")
    print("\nDATA QUALITY ENGINE COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    run_quality_engine()
