import sqlite3

DATABASE = "data/spendwise.db"


def register_user(username, password):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users(username, password) VALUES (?, ?)",
            (username, password)
        )
        conn.commit()
        return True
    
    except sqlite3.IntegrityError:
        return False
    
    finally:
        conn.close()


def login_user(username, password):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    )

    user = cursor.fetchone()
    
    conn.close()

    return user

def save_budget(username, budget):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT OR REPLACE INTO budget(username, weekly_budget)
        VALUES (?, ?)
        """,
        (username, budget)
    )

    conn.commit()
    conn.close()

def get_budget(username):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT weekly_budget FROM budget   WHERE username=?",
        (username,)
    )

    data = cursor.fetchone()

    conn.close()

    if data:
        return data[0]
    
    return 0

def get_total_expense(username):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT SUM(amount)
        FROM expenses
        WHERE username=?
        """,
        (username,)
    )

    total = cursor.fetchone()[0]

    conn.close()

    if total is None:
        return 0
    
    return total

def get_expenses(username):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, date, category, description, amount
        FROM expenses
        WHERE username=?
        ORDER BY date DESC
        """,
        (username,)
    )

    data = cursor.fetchall()

    conn.close()

    return data

def get_category_summary(username):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT category, SUM(amount)
        FROM expenses
        WHERE username=?
        GROUP BY category
        """,
        (username,)
    )

    data = cursor.fetchall()

    conn.close()

    return data

def delete_expense(expense_id):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM expenses
        WHERE id=?
        """,
        (expense_id,)
    )

    conn.commit()
    conn.close()

def add_expense(username, date, category, description, amount) :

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

def get_total_transactions(username):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM expenses
        WHERE username=?
        """,
        (username,)
    )

    total = cursor.fetchone()[0]

    conn.close()

    return total   