import sqlite3


# Task 3: Functions to add entries to each table

def add_publisher(cursor, name):
    try:
        cursor.execute("INSERT INTO publishers (name) VALUES (?)", (name,))
    except sqlite3.IntegrityError:
        print(f"{name} is already in the database.")


def add_magazine(cursor, name, publisher_name):
    # Find the publisher_id for this publisher
    cursor.execute("SELECT * FROM publishers WHERE name = ?", (publisher_name,))
    results = cursor.fetchall()
    if len(results) > 0:
        publisher_id = results[0][0]
    else:
        print(f"There was no publisher named {publisher_name}.")
        return
    try:
        cursor.execute("INSERT INTO magazines (name, publisher_id) VALUES (?, ?)", (name, publisher_id))
    except sqlite3.IntegrityError:
        print(f"{name} is already in the database.")


def add_subscriber(cursor, name, address):
    # Names and addresses are not unique on their own, so check both together
    cursor.execute("SELECT * FROM subscribers WHERE name = ? AND address = ?", (name, address)) 
    results = cursor.fetchall()
    if len(results) > 0:
        print(f"{name} at {address} is already in the database.")
        return
    cursor.execute("INSERT INTO subscribers (name, address) VALUES (?, ?)", (name, address))


def add_subscription(cursor, subscriber_name, subscriber_address, magazine_name, expiration_date):
    # Find the subscriber_id
    cursor.execute("SELECT * FROM subscribers WHERE name = ? AND address = ?", (subscriber_name, subscriber_address))
    results = cursor.fetchall()
    if len(results) > 0:
        subscriber_id = results[0][0]
    else:
        print(f"There was no subscriber named {subscriber_name} at {subscriber_address}.")
        return

    # Find the magazine_id
    cursor.execute("SELECT * FROM magazines WHERE name = ?", (magazine_name,))
    results = cursor.fetchall()
    if len(results) > 0:
        magazine_id = results[0][0]
    else:
        print(f"There was no magazine named {magazine_name}.")
        return

    # Don't add the same subscription twice
    cursor.execute("SELECT * FROM subscriptions WHERE subscriber_id = ? AND magazine_id = ?", (subscriber_id, magazine_id))
    results = cursor.fetchall()
    if len(results) > 0:
        print(f"{subscriber_name} already subscribes to {magazine_name}.")
        return

    cursor.execute("INSERT INTO subscriptions (subscriber_id, magazine_id, expiration_date) VALUES (?, ?, ?)",
                   (subscriber_id, magazine_id, expiration_date))


# Task 1: Create a new SQLite database
try:
    with sqlite3.connect("../db/magazines.db") as conn:
        conn.execute("PRAGMA foreign_keys = 1")
        cursor = conn.cursor()
        print("Database created and connected successfully.")

        # Task 2: Define database structure
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS publishers (
            publisher_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS magazines (
            magazine_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            publisher_id INTEGER NOT NULL,
            FOREIGN KEY (publisher_id) REFERENCES publishers (publisher_id)  
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS subscribers (
            subscriber_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            address TEXT NOT NULL
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            subscription_id INTEGER PRIMARY KEY,
            subscriber_id INTEGER NOT NULL,
            magazine_id INTEGER NOT NULL,
            expiration_date TEXT NOT NULL,
            FOREIGN KEY (subscriber_id) REFERENCES subscribers (subscriber_id),
            FOREIGN KEY (magazine_id) REFERENCES magazines (magazine_id)
        )
        """)
        print("Tables created successfully.")

        # Task 3: Populate tables with data
        add_publisher(cursor, "Conde Nast")
        add_publisher(cursor, "Hearst")
        add_publisher(cursor, "Dotdash Meredith")

        add_magazine(cursor, "The New Yorker", "Conde Nast")
        add_magazine(cursor, "Wired", "Conde Nast")
        add_magazine(cursor, "Popular Mechanics", "Hearst")
        add_magazine(cursor, "People", "Dotdash Meredith")

        add_subscriber(cursor, "Maya Johnson", "12 Oak St, Durham, NC")
        add_subscriber(cursor, "Leo Martinez", "45 Pine Ave, Raleigh, NC")
        add_subscriber(cursor, "Maya Johnson", "88 Elm Rd, Cary, NC")

        add_subscription(cursor, "Maya Johnson", "12 Oak St, Durham, NC", "Wired", "2027-06-30")
        add_subscription(cursor, "Leo Martinez", "45 Pine Ave, Raleigh, NC", "Popular Mechanics", "2027-01-15")
        add_subscription(cursor, "Maya Johnson", "88 Elm Rd, Cary, NC", "People", "2026-12-31")
        add_subscription(cursor, "Leo Martinez", "45 Pine Ave, Raleigh, NC", "The New Yorker", "2027-03-01")

        conn.commit()
        print("Sample data inserted successfully.")

        # Task 4: Write SQL queries
        print("\nAll subscribers:")
        cursor.execute("SELECT * FROM subscribers")
        for row in cursor.fetchall():
            print(row)

        print("\nAll magazines sorted by name:")
        cursor.execute("SELECT * FROM magazines ORDER BY name")
        for row in cursor.fetchall():
            print(row)

        print("\nMagazines published by Conde Nast:")

        cursor.execute("""
        SELECT magazines.name, publishers.name
        FROM magazines
        JOIN publishers ON magazines.publisher_id = publishers.publisher_id
        WHERE publishers.name = ?
        """, ("Conde Nast",))
        for row in cursor.fetchall():
            print(row)

    conn.close()

except sqlite3.Error as e:
    print(f"Database error: {e}")
