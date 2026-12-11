import os
import sqlite3

db_path = "../db/magazines.db"


def create_tables(conn):
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS publishers (
        publisher_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS magazines (
        magazine_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        publisher_id INTEGER NOT NULL,
        FOREIGN KEY (publisher_id) REFERENCES publishers (publisher_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS subscribers (
        subscriber_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        address TEXT NOT NULL,
        UNIQUE (name, address)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS subscriptions (
        subscription_id INTEGER PRIMARY KEY AUTOINCREMENT,
        subscriber_id INTEGER NOT NULL,
        magazine_id INTEGER NOT NULL,
        expiration_date TEXT NOT NULL,
        UNIQUE (subscriber_id, magazine_id),
        FOREIGN KEY (subscriber_id) REFERENCES subscribers (subscriber_id),
        FOREIGN KEY (magazine_id) REFERENCES magazines (magazine_id)
    )
    """)

    conn.commit()


# Each add_ function returns the id of the new row, or the id of the existing
# row if that entry is already in the table (so nothing is duplicated).
# It returns None if the insert failed.

def add_publisher(conn, name):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT publisher_id FROM publishers WHERE name = ?", (name,))
        row = cursor.fetchone()
        if row:
            print(f"Publisher '{name}' already exists.")
            return row[0]
        cursor.execute("INSERT INTO publishers (name) VALUES (?)", (name,))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.Error as e:
        conn.rollback()
        print(f"Error adding publisher '{name}': {e}")
        return None


def add_magazine(conn, name, publisher_id):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT magazine_id FROM magazines WHERE name = ?", (name,))
        row = cursor.fetchone()
        if row:
            print(f"Magazine '{name}' already exists.")
            return row[0]
        cursor.execute(
            "INSERT INTO magazines (name, publisher_id) VALUES (?, ?)",
            (name, publisher_id),
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.Error as e:
        conn.rollback()
        print(f"Error adding magazine '{name}': {e}")
        return None


def add_subscriber(conn, name, address):
    try:
        cursor = conn.cursor()
        # Names and addresses may repeat on their own, but not as a pair
        cursor.execute(
            "SELECT subscriber_id FROM subscribers WHERE name = ? AND address = ?",
            (name, address),
        )
        row = cursor.fetchone()
        if row:
            print(f"Subscriber '{name}' at '{address}' already exists.")
            return row[0]
        cursor.execute(
            "INSERT INTO subscribers (name, address) VALUES (?, ?)",
            (name, address),
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.Error as e:
        conn.rollback()
        print(f"Error adding subscriber '{name}': {e}")
        return None


def add_subscription(conn, subscriber_id, magazine_id, expiration_date):
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT subscription_id FROM subscriptions "
            "WHERE subscriber_id = ? AND magazine_id = ?",
            (subscriber_id, magazine_id),
        )
        row = cursor.fetchone()
        if row:
            print(
                f"Subscriber {subscriber_id} is already subscribed "
                f"to magazine {magazine_id}."
            )
            return row[0]
        cursor.execute(
            "INSERT INTO subscriptions (subscriber_id, magazine_id, expiration_date) "
            "VALUES (?, ?, ?)",
            (subscriber_id, magazine_id, expiration_date),
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.Error as e:
        conn.rollback()
        print(f"Error adding subscription: {e}")
        return None


def print_rows(title, cursor):
    print(f"\n{title}")
    for row in cursor.fetchall():
        print(row)


def run_queries(conn):
    cursor = conn.cursor()

    # 1. All information from the subscribers table
    cursor.execute("SELECT * FROM subscribers")
    print_rows("All subscribers:", cursor)

    # 2. All magazines sorted by name
    cursor.execute("SELECT * FROM magazines ORDER BY name")
    print_rows("Magazines sorted by name:", cursor)

    # 3. Magazines for one publisher (JOIN magazines to publishers)
    publisher_name = "Condé Nast"
    cursor.execute(
        """
        SELECT magazines.magazine_id, magazines.name, publishers.name
        FROM magazines
        JOIN publishers ON magazines.publisher_id = publishers.publisher_id
        WHERE publishers.name = ?
        ORDER BY magazines.name
        """,
        (publisher_name,),
    )
    print_rows(f"Magazines published by {publisher_name}:", cursor)


if __name__ == "__main__":
    # sqlite3 creates the database file, but not missing parent folders
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    try:
        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA foreign_keys = 1")
        print("Database connected successfully.")
    except sqlite3.Error as e:
        print(f"Error connecting to database: {e}")
    else:
        try:
            create_tables(conn)
            print("Tables created successfully.")

            # Publishers
            pub_ids = [
                add_publisher(conn, "Condé Nast"),
                add_publisher(conn, "Hearst"),
                add_publisher(conn, "Meredith"),
            ]

            # Magazines (two for the first publisher, one each for the others)
            mag_ids = [
                add_magazine(conn, "Vogue", pub_ids[0]),
                add_magazine(conn, "The New Yorker", pub_ids[0]),
                add_magazine(conn, "Esquire", pub_ids[1]),
                add_magazine(conn, "Better Homes & Gardens", pub_ids[2]),
            ]

            # Subscribers (two share a name but have different addresses)
            sub_ids = [
                add_subscriber(conn, "Alice Smith", "12 Oak St, Springfield"),
                add_subscriber(conn, "Bob Jones", "34 Pine Ave, Rivertown"),
                add_subscriber(conn, "Alice Smith", "56 Maple Rd, Lakeside"),
            ]

            # Subscriptions
            add_subscription(conn, sub_ids[0], mag_ids[0], "2027-06-30")
            add_subscription(conn, sub_ids[0], mag_ids[1], "2027-01-15")
            add_subscription(conn, sub_ids[1], mag_ids[2], "2026-12-31")
            add_subscription(conn, sub_ids[2], mag_ids[3], "2027-03-01")

            print("Data populated successfully.")

            run_queries(conn)
        except sqlite3.Error as e:
            print(f"Database error: {e}")
        finally:
            conn.close()
            print("Connection closed.")
