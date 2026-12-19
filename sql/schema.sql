-- Enable Foreign Key enforcement in SQLite
PRAGMA foreign_keys = ON;

-- 1. Lookup Table: Payment Accounts / Modes
CREATE TABLE IF NOT EXISTS accounts (
    account_id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_name TEXT NOT NULL UNIQUE,
    payment_channel TEXT DEFAULT 'General'
);

-- 2. Lookup Table: Spending Categories & Subcategories
CREATE TABLE IF NOT EXISTS categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL,
    subcategory_name TEXT DEFAULT 'Uncategorized',
    UNIQUE(category_name, subcategory_name)
);

-- 3. Core Fact Table: Cleaned Transactions
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    tx_hash TEXT NOT NULL UNIQUE,
    tx_date DATE NOT NULL,
    account_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    clean_merchant TEXT NOT NULL,
    raw_note TEXT,
    amount REAL NOT NULL CHECK (amount > 0),
    tx_type TEXT NOT NULL CHECK (tx_type IN ('Expense', 'Income', 'Transfer-Out')),
    currency TEXT DEFAULT 'INR',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (account_id) REFERENCES accounts(account_id),
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

-- 4. Standout Feature #3: Pipeline Execution Audit Log
CREATE TABLE IF NOT EXISTS pipeline_audit_log (
    run_id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_name TEXT NOT NULL,
    rows_read INTEGER NOT NULL DEFAULT 0,
    rows_inserted INTEGER NOT NULL DEFAULT 0,
    rows_quarantined INTEGER NOT NULL DEFAULT 0,
    net_cashflow REAL NOT NULL DEFAULT 0.0,
    run_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. Standout Feature #1: Dead-Letter Queue (Quarantine Table)
CREATE TABLE IF NOT EXISTS rejected_transactions (
    reject_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id INTEGER NOT NULL,
    raw_row_data TEXT NOT NULL,
    error_reason TEXT NOT NULL,
    rejected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (run_id) REFERENCES pipeline_audit_log(run_id)
);