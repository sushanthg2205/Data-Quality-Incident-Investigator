
import pandas as pd

VALID_STATUSES = {
    "CREATED",
    "PROCESSING",
    "SHIPPED",
    "DELIVERED",
    "CANCELLED",
}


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
        "dataset": "orders",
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


def validate_orders(df: pd.DataFrame) -> list[dict]:
    incidents = []

    required_columns = [
        "order_id",
        "customer_id",
        "amount",
        "quantity",
        "status",
        "order_date",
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
                        rule_id=f"ORDER_MISSING_{column.upper()}",
                        severity="HIGH",
                        row_number=index + 2,
                        record_id=row["order_id"] or "UNKNOWN",
                        column=column,
                        description=f"Missing value in {column}",
                    )
                )

    # Duplicate order IDs
    duplicate_mask = (
        df["order_id"].notna()
        & df["order_id"].astype(str).str.strip().ne("")
        & df["order_id"].duplicated(keep=False)
    )

    for index in df.index[duplicate_mask]:
        row = df.loc[index]

        incidents.append(
            create_incident(
                "ORDER_DUPLICATE_ID",
                "HIGH",
                index + 2,
                row["order_id"],
                "order_id",
                "Duplicate order ID detected",
                row["order_id"],
            )
        )

    # Invalid amounts
    amounts = pd.to_numeric(df["amount"], errors="coerce")

    for index, amount in amounts.items():
        if pd.notna(amount) and amount <= 0:
            incidents.append(
                create_incident(
                    "ORDER_INVALID_AMOUNT",
                    "HIGH",
                    index + 2,
                    df.loc[index, "order_id"],
                    "amount",
                    "Order amount must be greater than zero",
                    amount,
                )
            )

    # Invalid quantities
    quantities = pd.to_numeric(df["quantity"], errors="coerce")

    for index, quantity in quantities.items():
        if pd.notna(quantity):
            if quantity <= 0 or not float(quantity).is_integer():
                incidents.append(
                    create_incident(
                        "ORDER_INVALID_QUANTITY",
                        "MEDIUM",
                        index + 2,
                        df.loc[index, "order_id"],
                        "quantity",
                        "Quantity must be a positive integer",
                        quantity,
                    )
                )

    # Invalid statuses
    for index, status in df["status"].items():
        if pd.notna(status):
            if str(status).strip().upper() not in VALID_STATUSES:
                incidents.append(
                    create_incident(
                        "ORDER_INVALID_STATUS",
                        "MEDIUM",
                        index + 2,
                        df.loc[index, "order_id"],
                        "status",
                        "Order status is not supported",
                        status,
                    )
                )

    # Invalid dates
    dates = pd.to_datetime(
        df["order_date"],
        errors="coerce",
    )

    for index, parsed_date in dates.items():
        if pd.isna(parsed_date) and pd.notna(df.loc[index, "order_date"]):
            incidents.append(
                create_incident(
                    "ORDER_INVALID_DATE",
                    "MEDIUM",
                    index + 2,
                    df.loc[index, "order_id"],
                    "order_date",
                    "Invalid order date",
                    df.loc[index, "order_date"],
                )
            )

    return incidents


def main():
    print("=" * 55)
    print("ORDER DATA QUALITY VALIDATION")
    print("=" * 55)

    df = pd.read_csv("data/orders.csv")

    incidents = validate_orders(df)

    print(f"\nTotal order records: {len(df)}")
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
