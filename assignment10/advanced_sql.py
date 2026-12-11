import os
import sqlite3

# lesson.db lives in python_homework/db, one level above this folder
db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "db", "lesson.db")

conn = sqlite3.connect(db_path)
conn.execute("PRAGMA foreign_keys = 1")
cursor = conn.cursor()

# Task 1: total price of each of the first 5 orders
cursor.execute("""
    SELECT o.order_id, SUM(p.price * l.quantity) AS total_price
    FROM orders o
    JOIN line_items l ON o.order_id = l.order_id
    JOIN products p ON l.product_id = p.product_id
    GROUP BY o.order_id
    ORDER BY o.order_id
    LIMIT 5
""")

print("order_id | total_price")
for order_id, total_price in cursor.fetchall():
    print(f"{order_id} | {total_price:.2f}")

# Task 2: average order price for each customer
cursor.execute("""
    SELECT c.customer_name, AVG(t.total_price) AS average_total_price
    FROM customers c
    LEFT JOIN (
        SELECT o.customer_id AS customer_id_b, SUM(p.price * l.quantity) AS total_price
        FROM orders o
        JOIN line_items l ON o.order_id = l.order_id
        JOIN products p ON l.product_id = p.product_id
        GROUP BY o.order_id
    ) AS t ON c.customer_id = t.customer_id_b
    GROUP BY c.customer_id
""")

print()
print("customer_name | average_total_price")
for name, avg_price in cursor.fetchall():
    avg_text = "no orders" if avg_price is None else f"{avg_price:.2f}"
    print(f"{name} | {avg_text}")

conn.close()
