
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)


def write_csv(filename, columns, rows):
    path = DATA_DIR / filename

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Created {path}: {len(rows)} records")


def generate_customers():
    rows = []

    for i in range(1, 101):
        rows.append({
            "customer_id": f"CUST{i:04d}",
            "customer_name": f"Customer {i}",
            "email": f"customer{i}@example.com",
            "phone": f"98765{i:05d}",
            "city": random.choice([
                "Hyderabad", "Bengaluru", "Mumbai",
                "Chennai", "Delhi"
            ]),
            "created_date": (
                date(2025, 1, 1) + timedelta(days=i)
            ).isoformat()
        })

    # Intentional data quality issues
    for i in [4, 14, 24, 34, 44]:
        rows[i - 1]["email"] = ""

    for i in [9, 19, 29, 39, 49]:
        rows[i - 1]["phone"] = "INVALID"

    rows[99]["customer_id"] = "CUST0001"

    write_csv(
        "customers.csv",
        list(rows[0].keys()),
        rows
    )


def generate_orders():
    rows = []

    for i in range(1, 201):
        rows.append({
            "order_id": f"ORD{i:04d}",
            "customer_id": f"CUST{random.randint(1, 100):04d}",
            "product": random.choice([
                "Laptop", "Mobile", "Television",
                "Headphones", "Camera"
            ]),
            "quantity": random.randint(1, 5),
            "amount": round(random.uniform(500, 75000), 2),
            "status": random.choice([
                "CREATED", "PROCESSING",
                "SHIPPED", "DELIVERED"
            ]),
            "order_date": (
                date(2026, 1, 1) + timedelta(days=i % 300)
            ).isoformat()
        })

    # Intentional data quality issues
    for i in [10, 30, 50, 70]:
        rows[i - 1]["amount"] = -1500

    for i in [15, 35, 55, 75, 95]:
        rows[i - 1]["customer_id"] = ""

    for i in [20, 40, 60, 80]:
        rows[i - 1]["status"] = "INVALID_STATUS"

    rows[199]["order_id"] = "ORD0001"

    write_csv(
        "orders.csv",
        list(rows[0].keys()),
        rows
    )


def generate_sales():
    rows = []

    for i in range(1, 151):
        rows.append({
            "transaction_id": f"TXN{i:04d}",
            "product": random.choice([
                "Laptop", "Mobile", "Television",
                "Headphones", "Camera"
            ]),
            "region": random.choice([
                "North", "South", "East", "West"
            ]),
            "sales_amount": round(random.uniform(1000, 100000), 2),
            "quantity": random.randint(1, 10),
            "sales_date": (
                date(2026, 1, 1) + timedelta(days=i % 300)
            ).isoformat()
        })

    # Intentional data quality issues
    for i in [5, 25, 45, 65, 85]:
        rows[i - 1]["sales_amount"] = ""

    for i in [10, 30, 50, 70]:
        rows[i - 1]["sales_date"] = "INVALID_DATE"

    for i in [15, 35, 55]:
        rows[i - 1]["product"] = ""

    rows[149]["transaction_id"] = "TXN0001"

    write_csv(
        "sales.csv",
        list(rows[0].keys()),
        rows
    )


if __name__ == "__main__":
    print("=" * 50)
    print("DATA QUALITY INCIDENT INVESTIGATOR")
    print("GENERATING BUSINESS DATASETS")
    print("=" * 50)

    generate_customers()
    generate_orders()
    generate_sales()

    print("\nALL DATASETS GENERATED SUCCESSFULLY")
