
import sqlite3


# Function to create database tables
def create_tables(conn):
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS publishers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS magazines (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            publisher_id INTEGER NOT NULL,
            FOREIGN KEY (publisher_id) REFERENCES publishers(id)
        );

        CREATE TABLE IF NOT EXISTS subscribers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            address TEXT NOT NULL,
            UNIQUE (name, address)
        );

        CREATE TABLE IF NOT EXISTS subscriptions (
            id INTEGER PRIMARY KEY,
            subscriber_id INTEGER NOT NULL,
            magazine_id INTEGER NOT NULL,
            expiration_date TEXT NOT NULL,
            UNIQUE (subscriber_id, magazine_id, expiration_date),
            FOREIGN KEY (subscriber_id) REFERENCES subscribers(id),
            FOREIGN KEY (magazine_id) REFERENCES magazines(id)
        );
    """)

# Function to add a publisher
def add_publisher(conn, name):
    try:
        cursor = conn.execute(
            "SELECT id FROM publishers WHERE name = ?",
            (name,)
        )
        result = cursor.fetchone()

        if result:
            print("Publisher already exists:", name)
            return result[0]

        cursor = conn.execute(
            "INSERT INTO publishers (name) VALUES (?)",
            (name,)
        )

        print("Publisher added:", name)
        return cursor.lastrowid

    except sqlite3.Error as error:
        print("Error adding publisher:", error)
        return None


# Function to add a magazine
def add_magazine(conn, name, publisher_id):
    try:
        cursor = conn.execute(
            "SELECT id FROM magazines WHERE name = ?",
            (name,)
        )
        result = cursor.fetchone()

        if result:
            print("Magazine already exists:", name)
            return result[0]

        cursor = conn.execute(
            """INSERT INTO magazines (name, publisher_id)
               VALUES (?, ?)""",
            (name, publisher_id)
        )

        print("Magazine added:", name)
        return cursor.lastrowid

    except sqlite3.Error as error:
        print("Error adding magazine:", error)
        return None


# Function to add a subscriber
def add_subscriber(conn, name, address):
    try:
        cursor = conn.execute(
            """SELECT id FROM subscribers
               WHERE name = ? AND address = ?""",
            (name, address)
        )
        result = cursor.fetchone()

        if result:
            print("Subscriber already exists:", name)
            return result[0]

        cursor = conn.execute(
            """INSERT INTO subscribers (name, address)
               VALUES (?, ?)""",
            (name, address)
        )

        print("Subscriber added:", name)
        return cursor.lastrowid

    except sqlite3.Error as error:
        print("Error adding subscriber:", error)
        return None


# Function to add a subscription
def add_subscription(conn, subscriber_id, magazine_id, expiration_date):
    try:
        cursor = conn.execute(
            """SELECT id FROM subscriptions
               WHERE subscriber_id = ?
               AND magazine_id = ?
               AND expiration_date = ?""",
            (subscriber_id, magazine_id, expiration_date)
        )
        result = cursor.fetchone()

        if result:
            print("Subscription already exists.")
            return result[0]

        cursor = conn.execute(
            """INSERT INTO subscriptions
               (subscriber_id, magazine_id, expiration_date)
               VALUES (?, ?, ?)""",
            (subscriber_id, magazine_id, expiration_date)
        )

        print("Subscription added successfully.")
        return cursor.lastrowid

    except sqlite3.Error as error:
        print("Error adding subscription:", error)
        return None


# Main program
try:
    # Connect to the database
    conn = sqlite3.connect("../db/magazines.db")

    # Enable foreign key checking (required by assignment)
    conn.execute("PRAGMA foreign_keys = 1")
    # Create database tables
    create_tables(conn)

    # Add publishers
    publisher1 = add_publisher(conn, "Penguin Random House")
    publisher2 = add_publisher(conn, "Condé Nast")
    publisher3 = add_publisher(conn, "Hearst")

    # Add magazines
    magazine1 = add_magazine(conn, "Vogue", publisher2)
    magazine2 = add_magazine(conn, "The New Yorker", publisher2)
    magazine3 = add_magazine(conn, "Cosmopolitan", publisher3)

    # Add subscribers
    subscriber1 = add_subscriber(
        conn, "John Smith", "123 Main Street"
    )
    subscriber2 = add_subscriber(
        conn, "Mary Johnson", "456 Oak Avenue"
    )
    subscriber3 = add_subscriber(
        conn, "John Smith", "789 Pine Road"
    )

    # Add subscriptions
    add_subscription(
        conn, subscriber1, magazine1, "2027-12-01"
    )
    add_subscription(
        conn, subscriber2, magazine2, "2027-11-15"
    )
    add_subscription(
        conn, subscriber3, magazine3, "2027-10-20"
    )

    # Save all changes
    conn.commit()

    print("\nAll data saved successfully!")

    # Query 1: Retrieve all subscribers
    print("\nAll subscribers:")
    cursor = conn.execute("SELECT * FROM subscribers")

    for row in cursor.fetchall():
        print(row)

    # Query 2: Retrieve all magazines sorted by name
    print("\nAll magazines sorted by name:")
    cursor = conn.execute(
        "SELECT * FROM magazines ORDER BY name"
    )

    for row in cursor.fetchall():
        print(row)

    # Query 3: Find magazines published by Condé Nast
    print("\nMagazines published by Condé Nast:")

    cursor = conn.execute("""
        SELECT magazines.name, publishers.name
        FROM magazines
        JOIN publishers
        ON magazines.publisher_id = publishers.id
        WHERE publishers.name = ?
    """, ("Condé Nast",))

    for row in cursor.fetchall():
        print(row)


except sqlite3.Error as error:
    print("Database error:", error)

finally:
    if "conn" in locals():
        conn.close()
        print("Database connection closed.")
