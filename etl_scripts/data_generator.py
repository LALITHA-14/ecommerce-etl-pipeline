"""
data_generator.py

Generates sample ecommerce order CSV files for the ETL pipeline.
"""

import csv
import os
import random
from datetime import datetime, timedelta

PRODUCTS = [
    "Laptop",
    "Keyboard",
    "Mouse",
    "Monitor",
    "Headphones",
    "USB Cable",
    "SSD",
    "RAM",
    "Webcam",
    "Printer"
]

CUSTOMERS = [
    "CUST001",
    "CUST002",
    "CUST003",
    "CUST004",
    "CUST005",
    "CUST006",
    "CUST007",
    "CUST008",
    "CUST009",
    "CUST010"
]


def ensure_directory(path):
    """Create directory if it doesn't exist."""
    os.makedirs(path, exist_ok=True)


def generate_order(order_id, order_date):
    """
    Generate one random order.
    Some records are intentionally invalid to test ETL validation.
    """

    customer_id = random.choice(CUSTOMERS)
    product_name = random.choice(PRODUCTS)

    quantity = random.randint(1, 5)
    item_price = round(random.uniform(10, 1500), 2)

    # Introduce bad records (about 5%)
    if random.random() < 0.05:
        quantity = 0

    if random.random() < 0.05:
        item_price = -25

    if random.random() < 0.05:
        customer_id = ""

    total_amount = round(quantity * item_price, 2)

    return {
        "order_id": order_id,
        "customer_id": customer_id,
        "product_name": product_name,
        "quantity": quantity,
        "item_price": item_price,
        "total_amount": total_amount,
        "order_date": order_date,
    }


def generate_sample_data(
    num_days=3,
    rows_per_day=500,
    output_dir="data/raw_orders",
    seed=42,
):
    """
    Generate multiple CSV batch files.

    Returns:
        list of generated file paths.
    """

    random.seed(seed)

    ensure_directory(output_dir)

    generated_files = []

    order_counter = 100000

    for day_offset in range(num_days):

        order_date = (
            datetime.now().date() - timedelta(days=day_offset)
        ).isoformat()

        filename = os.path.join(
            output_dir,
            f"orders_{order_date}.csv",
        )

        with open(filename, "w", newline="", encoding="utf-8") as csvfile:

            writer = csv.DictWriter(
                csvfile,
                fieldnames=[
                    "order_id",
                    "customer_id",
                    "product_name",
                    "quantity",
                    "item_price",
                    "total_amount",
                    "order_date",
                ],
            )

            writer.writeheader()

            for _ in range(rows_per_day):

                order_counter += 1

                writer.writerow(
                    generate_order(
                        f"ORD{order_counter}",
                        order_date,
                    )
                )

        generated_files.append(filename)

    return generated_files


if __name__ == "__main__":

    files = generate_sample_data()

    print(f"Generated {len(files)} batch file(s):")

    for file in files:
        print(f"  {os.path.abspath(file)}")