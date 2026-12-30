import argparse
from src.db import get_connection, init_db
from src.ingest import run_pipeline

def show_report():
    """Applies analytical views and prints clean budget & anomaly insights."""
    conn = get_connection()
    init_db(conn)
    with open("sql/analytics.sql", "r", encoding="utf-8") as f:
        conn.executescript(f.read())

    print("\n=== TOP SPENDING CATEGORIES ===")
    for cat, count, total, avg in conn.execute("SELECT * FROM vw_category_spend LIMIT 5").fetchall():
        print(f"- {cat:<20} | Txns: {count:<4} | Total: INR {total:>10.2f} | Avg: INR {avg:>8.2f}")

    print("\n=== RECENT MONTHLY CASHFLOW (LAST 5 MONTHS) ===")
    for month, inc, exp, net in conn.execute("SELECT * FROM vw_monthly_cashflow LIMIT 5").fetchall():
        print(f"- {month} | Income: INR {inc:>10.2f} | Expense: INR {exp:>10.2f} | Net: INR {net:>10.2f}")

    print("\n=== HIGH-SPEND ALERTS (> 3x CATEGORY AVG) ===")
    alerts = conn.execute("SELECT * FROM vw_unusual_expenses LIMIT 5").fetchall()
    for tx_date, cat, merchant, amt, avg in alerts:
        print(f"- [{tx_date}] {cat}: {merchant} -> INR {amt:.2f} (Cat Avg: INR {avg:.2f})")

    conn.close()

def show_audit():
    """Prints execution history and recent quarantined rows."""
    conn = get_connection()
    init_db(conn)
    print("\n=== PIPELINE EXECUTION AUDIT LOG ===")
    runs = conn.execute(
        "SELECT run_id, file_name, rows_read, rows_inserted, rows_quarantined, net_cashflow FROM pipeline_audit_log ORDER BY run_id DESC LIMIT 5"
    ).fetchall()
    for r in runs:
        print(f"Run #{r[0]} | File: {r[1]} | Read: {r[2]} | Inserted: {r[3]} | Quarantined: {r[4]} | Net: INR {r[5]:.2f}")
    conn.close()

def main():
    parser = argparse.ArgumentParser(description="Smart Campus & Household Expense Pipeline CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Command 1: ingest <csv_path>
    ingest_parser = subparsers.add_parser("ingest", help="Ingest a CSV file into the database")
    ingest_parser.add_argument("csv_path", nargs="?", default="data/daily_transactions.csv", help="Path to CSV file")

    # Command 2: report
    subparsers.add_parser("report", help="Display monthly cashflow, category spend, and anomaly alerts")

    # Command 3: audit
    subparsers.add_parser("audit", help="Display pipeline run history and quarantine counts")

    args = parser.parse_args()
    if args.command == "ingest":
        run_pipeline(args.csv_path)
    elif args.command == "report":
        show_report()
    elif args.command == "audit":
        show_audit()

if __name__ == "__main__":
    main()