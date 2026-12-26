import sqlite3

DB_PATH = "expense_tracker.db"

def get_connection(db_path=DB_PATH):
    """Connects to SQLite and strictly enables Foreign Key enforcement."""
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db(conn, schema_path="sql/schema.sql"):
    """Creates all 5 tables if they do not already exist."""
    with open(schema_path, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.commit()

def get_or_create_account(conn, account_name):
    """Fetches existing account_id or creates a new account row safely."""
    clean_name = account_name.strip() if account_name and account_name.strip() else "Unknown Account"
    channel = "Bank/UPI" if "bank" in clean_name.lower() else ("Card" if "card" in clean_name.lower() else "Cash/Other")
    
    conn.execute(
        "INSERT OR IGNORE INTO accounts (account_name, payment_channel) VALUES (?, ?)",
        (clean_name, channel)
    )
    row = conn.execute("SELECT account_id FROM accounts WHERE account_name = ?", (clean_name,)).fetchone()
    return row[0]

def get_or_create_category(conn, category_name, subcategory_name):
    """Fetches existing category_id or creates a new category/subcategory pair."""
    clean_cat = category_name.strip() if category_name and category_name.strip() else "Uncategorized"
    clean_sub = subcategory_name.strip() if subcategory_name and subcategory_name.strip() else "Uncategorized"
    
    conn.execute(
        "INSERT OR IGNORE INTO categories (category_name, subcategory_name) VALUES (?, ?)",
        (clean_cat, clean_sub)
    )
    row = conn.execute(
        "SELECT category_id FROM categories WHERE category_name = ? AND subcategory_name = ?",
        (clean_cat, clean_sub)
    ).fetchone()
    return row[0]