import os
import sqlite3

db_path = "../db/magazines.db"

# sqlite3 creates the database file, but not missing parent folders
os.makedirs(os.path.dirname(db_path), exist_ok=True)

try:
    conn = sqlite3.connect(db_path)
    print("Database created and connected successfully.")
except sqlite3.Error as e:
    print(f"Error connecting to database: {e}")
else:
    conn.close()
    print("Connection closed.")
