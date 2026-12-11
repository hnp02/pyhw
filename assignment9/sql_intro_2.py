import os
import sqlite3

import pandas as pd

# Paths are built from this file's location so the script works from any folder
base_dir = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(base_dir, "..", "db", "lesson.db")
csv_path = os.path.join(base_dir, "order_summary.csv")

with sqlite3.connect(db_path) as conn:
    # Read the joined line_items and products data into a DataFrame
    sql = """
    SELECT line_items.line_item_id, line_items.quantity, line_items.product_id,
           products.product_name, products.price
    FROM line_items
    JOIN products ON line_items.product_id = products.product_id
    """
    df = pd.read_sql_query(sql, conn)

print("First 5 rows of the joined data:")
print(df.head())

# Add a total column: quantity times price
df["total"] = df["quantity"] * df["price"]
print("\nFirst 5 rows with total:")
print(df.head())

# Group by product: number of line items, total sales, and the product name
summary = df.groupby("product_id").agg(
    {"line_item_id": "count", "total": "sum", "product_name": "first"}
)
print("\nFirst 5 rows of the grouped data:")
print(summary.head())

# Sort by product name
summary = summary.sort_values("product_name")
print("\nFirst 5 rows sorted by product_name:")
print(summary.head())

# Write the summary to a CSV file in the assignment9 directory
summary.to_csv(csv_path)
print(f"\nSummary written to {csv_path}")
