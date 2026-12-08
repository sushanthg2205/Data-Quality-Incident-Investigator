
import re

import pandas as pd

EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
)

PHONE_PATTERN = re.compile(r"^[6-9]\d{9}$")


def create_incident(
    rule_id,
    severity,
    row_number,
    record_id,
    column,
    description,
    observed_value=None,
):
    return {
        "dataset": "customers",
        "rule_id": rule_id,
        "severity": severity,
        "row_number": int(row_number),
        "record_id": str(record_id),
        "column": column,
        "description": description,
        "observed_value": (
            str(observed_value)
            if observed_value is not None
            else None
        ),
    }


def validate_customers(df: pd.DataFrame) -> list[dict]:
    incidents = []

    required_columns = [
        "customer_id",
        "customer_name",
        "email",
        "phone",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Check missing values
    for index, row in df.iterrows():
        customer_id = row["customer_id"]

        for column in required_columns:
            value = row[column]

            if pd.isna(value) or str(value).strip() == "":
                incidents.append(
                    create_incident(
                        rule_id=f"CUSTOMER_MISSING_{column.upper()}",
                        severity="HIGH" if column == "customer_id" else "MEDIUM",
                        row_number=index + 2,
                        record_id=customer_id or "UNKNOWN",
                        column=column,
                        description=f"Missing value in {column}",
                    )
                )

    # Check invalid email addresses
    for index, row in df.iterrows():
        email = row["email"]

        if pd.notna(email) and str(email).strip():
            if not EMAIL_PATTERN.match(str(email).strip()):
                incidents.append(
                    create_incident(
                        rule_id="CUSTOMER_INVALID_EMAIL",
                        severity="MEDIUM",
                        row_number=index + 2,
                        record_id=row["customer_id"],
                        column="email",
                        description="Invalid email address format",
                        observed_value=email,
                    )
                )

    # Check invalid phone numbers
    for index, row in df.iterrows():
        phone = row["phone"]

        if pd.notna(phone) and str(phone).strip():
            if not PHONE_PATTERN.fullmatch(str(phone).strip()):
                incidents.append(
                    create_incident(
                        rule_id="CUSTOMER_INVALID_PHONE",
                        severity="MEDIUM",
                        row_number=index + 2,
                        record_id=row["customer_id"],
                        column="phone",
                        description="Phone number must contain 10 valid digits",
                        observed_value=phone,
                    )
                )

    # Check duplicate customer IDs
    duplicate_mask = (
        df["customer_id"].notna()
        & df["customer_id"].astype(str).str.strip().ne("")
        & df["customer_id"].duplicated(keep=False)
    )

    for index in df.index[duplicate_mask]:
        row = df.loc[index]

        incidents.append(
            create_incident(
                rule_id="CUSTOMER_DUPLICATE_ID",
                severity="HIGH",
                row_number=index + 2,
                record_id=row["customer_id"],
                column="customer_id",
                description="Duplicate customer ID detected",
                observed_value=row["customer_id"],
            )
        )

    return incidents


def main():
    input_path = "data/customers.csv"

    print("=" * 55)
    print("CUSTOMER DATA QUALITY VALIDATION")
    print("=" * 55)

    df = pd.read_csv(input_path)

    incidents = validate_customers(df)

    print(f"\nTotal customer records: {len(df)}")
    print(f"Total incidents detected: {len(incidents)}")

    print("\nINCIDENT SUMMARY")

    summary = {}

    for incident in incidents:
        rule = incident["rule_id"]
        summary[rule] = summary.get(rule, 0) + 1

    for rule, count in summary.items():
        print(f"{rule}: {count}")

    print("\nVALIDATION COMPLETED")


if __name__ == "__main__":
    main()
