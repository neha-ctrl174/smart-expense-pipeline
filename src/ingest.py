import csv
import hashlib
import json
import sqlite3
from datetime import datetime
from src.db import get_connection, init_db, get_or_create_account, get_or_create_category
from src.cleaner import clean_merchant_name

def parse_date(raw_date):
    """Tries both DD/MM/YYYY HH:MM:SS and DD/MM/YYYY formats, returning YYYY-MM-DD."""
    raw_date = raw_date.strip()
    for fmt in ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y"):
        try:
            return datetime.strptime(raw_date, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError(f"Invalid date format: {raw_date}")

def generate_tx_hash(tx_date, mode, category, note, amount):
    """Creates a unique SHA-256 fingerprint to prevent duplicate CSV uploads."""
    raw_key = f"{tx_date}|{mode}|{category}|{note}|{amount}"
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

def quarantine_row(conn, run_id, row_dict, reason):
    """Standout Feature #1: Sends bad/duplicate rows to rejected_transactions instead of crashing."""
    conn.execute(
        "INSERT INTO rejected_transactions (run_id, raw_row_data, error_reason) VALUES (?, ?, ?)",
        (run_id, json.dumps(row_dict), reason)
    )

def run_pipeline(csv_path="data/daily_transactions.csv"):
    conn = get_connection()
    init_db(conn)

    # 1. Start Audit Log Run (Standout Feature #3)
    cursor = conn.execute("INSERT INTO pipeline_audit_log (file_name) VALUES (?)", (csv_path,))
    run_id = cursor.lastrowid

    rows_read = rows_inserted = rows_quarantined = 0
    net_cashflow = 0.0

    with open(csv_path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows_read += 1
            try:
                # Clean & Validate inputs
                tx_date = parse_date(row["Date"])
                amount = float(row["Amount"])
                tx_type = row["Income/Expense"].strip()
                raw_note = (row["Note"] or "").strip() or (row["Subcategory"] or "").strip() or "General Expense"
                clean_merchant = clean_merchant_name(raw_note, fallback_subcategory=row.get("Subcategory"))
                currency = (row.get("Currency") or "INR").strip()
                

                # Lookup IDs & Generate Hash
                account_id = get_or_create_account(conn, row["Mode"])
                category_id = get_or_create_category(conn, row["Category"], row["Subcategory"])
                tx_hash = generate_tx_hash(tx_date, row["Mode"].strip(), row["Category"].strip(), raw_note, amount)


                # Insert into transactions & update net_cashflow
                conn.execute(
                    """INSERT INTO transactions 
                       (tx_hash, tx_date, account_id, category_id, clean_merchant, raw_note, amount, tx_type, currency)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (tx_hash, tx_date, account_id, category_id, clean_merchant, raw_note, amount, tx_type, currency)
                )
                rows_inserted += 1
                if tx_type == "Income":
                    net_cashflow += amount
                elif tx_type == "Expense":
                    net_cashflow -= amount

            except (ValueError, KeyError, sqlite3.IntegrityError) as err:
                quarantine_row(conn, run_id, row, str(err))
                rows_quarantined += 1

    # Finalize Audit Log
    conn.execute(
        """UPDATE pipeline_audit_log
           SET rows_read = ?, rows_inserted = ?, rows_quarantined = ?, net_cashflow = ?
           WHERE run_id = ?""",
        (rows_read, rows_inserted, rows_quarantined, round(net_cashflow, 2), run_id)
    )
    conn.commit()
    conn.close()
    print(f"Run #{run_id} Complete | Read: {rows_read} | Inserted: {rows_inserted} | Quarantined: {rows_quarantined} | Net Cashflow: {net_cashflow:.2f}")

if __name__ == "__main__":
    run_pipeline()