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

# Task 3: create an order for Perez and Sons, entered by Miranda Harris,
# for 10 of each of the 5 least expensive products
cursor.execute("SELECT customer_id FROM customers WHERE customer_name = ?", ("Perez and Sons",))
customer_id = cursor.fetchone()[0]

cursor.execute("SELECT product_id FROM products ORDER BY price LIMIT 5")
product_ids = [row[0] for row in cursor.fetchall()]

cursor.execute(
    "SELECT employee_id FROM employees WHERE first_name = ? AND last_name = ?",
    ("Miranda", "Harris"),
)
employee_id = cursor.fetchone()[0]

try:
    # Both the order and its line items are inserted in one transaction
    cursor.execute(
        "INSERT INTO orders (customer_id, employee_id, date) VALUES (?, ?, date('now')) RETURNING order_id",
        (customer_id, employee_id),
    )
    order_id = cursor.fetchone()[0]

    for product_id in product_ids:
        cursor.execute(
            "INSERT INTO line_items (order_id, product_id, quantity) VALUES (?, ?, ?)",
            (order_id, product_id, 10),
        )
    conn.commit()
except sqlite3.Error as e:
    conn.rollback()
    print("Order failed, rolled back:", e)
    conn.close()
    raise

cursor.execute("""
    SELECT l.line_item_id, l.quantity, p.product_name
    FROM line_items l
    JOIN products p ON l.product_id = p.product_id
    WHERE l.order_id = ?
    ORDER BY l.line_item_id
""", (order_id,))

print()
print(f"New order {order_id} for customer {customer_id}:")
print("line_item_id | quantity | product_name")
for line_item_id, quantity, product_name in cursor.fetchall():
    print(f"{line_item_id} | {quantity} | {product_name}")

conn.close()
