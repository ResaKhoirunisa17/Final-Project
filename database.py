import sqlite3
import os

# Membuat folder data jika belum ada 
os.makedirs("data", exist_ok=True)

DATABASE = "data/spendwise.db"


def create_database():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # ==========================
    # Tabel Users
    # ==========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )              
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS budget (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        weekly_budget REAL               
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        date TEXT,
        category TEXT,
        description TEXT,
        amount REAL
    )
    """)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_database()
    print("✅ Database created successfully!")

def add_expense(username, date, category, description, amount):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO expenses(username, date, category, description, amount)
        VALUES (?, ?, ?, ?, ?)
        """,
        (username, date, category, description, amount)
    )

    conn.commit()
    conn.close()