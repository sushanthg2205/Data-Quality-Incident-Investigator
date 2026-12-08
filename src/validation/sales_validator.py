
import pandas as pd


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
        "dataset": "sales",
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


def validate_sales(df: pd.DataFrame) -> list[dict]:
    incidents = []

    required_columns = [
        "transaction_id",
        "product",
        "region",
        "sales_amount",
        "quantity",
        "sales_date",
    ]

    missing_columns = [
        col for col in required_columns if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Missing values
    for index, row in df.iterrows():
        for column in required_columns:
            value = row[column]

            if pd.isna(value) or str(value).strip() == "":
                incidents.append(
                    create_incident(
                        f"SALES_MISSING_{column.upper()}",
                        "HIGH",
                        index + 2,
                        row["transaction_id"] or "UNKNOWN",
                        column,
                        f"Missing value in {column}",
                    )
                )

    # Duplicate transaction IDs
    duplicate_mask = (
        df["transaction_id"].notna()
        & df["transaction_id"].astype(str).str.strip().ne("")
        & df["transaction_id"].duplicated(keep=False)
    )

    for index in df.index[duplicate_mask]:
        row = df.loc[index]

        incidents.append(
            create_incident(
                "SALES_DUPLICATE_TRANSACTION_ID",
                "HIGH",
                index + 2,
                row["transaction_id"],
                "transaction_id",
                "Duplicate transaction ID detected",
                row["transaction_id"],
            )
        )

    # Invalid sales amounts
    amounts = pd.to_numeric(
        df["sales_amount"],
        errors="coerce",
    )

    for index, amount in amounts.items():
        if pd.notna(amount) and amount <= 0:
            incidents.append(
                create_incident(
                    "SALES_INVALID_AMOUNT",
                    "HIGH",
                    index + 2,
                    df.loc[index, "transaction_id"],
                    "sales_amount",
                    "Sales amount must be greater than zero",
                    amount,
                )
            )

    # Invalid quantities
    quantities = pd.to_numeric(
        df["quantity"],
        errors="coerce",
    )

    for index, quantity in quantities.items():
        if pd.notna(quantity):
            if quantity <= 0 or not float(quantity).is_integer():
                incidents.append(
                    create_incident(
                        "SALES_INVALID_QUANTITY",
                        "MEDIUM",
                        index + 2,
                        df.loc[index, "transaction_id"],
                        "quantity",
                        "Quantity must be a positive integer",
                        quantity,
                    )
                )

    # Invalid sales dates
    dates = pd.to_datetime(
        df["sales_date"],
        errors="coerce",
    )

    for index, parsed_date in dates.items():
        if pd.isna(parsed_date) and pd.notna(
            df.loc[index, "sales_date"]
        ):
            incidents.append(
                create_incident(
                    "SALES_INVALID_DATE",
                    "MEDIUM",
                    index + 2,
                    df.loc[index, "transaction_id"],
                    "sales_date",
                    "Invalid sales date",
                    df.loc[index, "sales_date"],
                )
            )

    return incidents


def main():
    print("=" * 55)
    print("SALES DATA QUALITY VALIDATION")
    print("=" * 55)

    df = pd.read_csv("data/sales.csv")

    incidents = validate_sales(df)

    print(f"\nTotal sales records: {len(df)}")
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
