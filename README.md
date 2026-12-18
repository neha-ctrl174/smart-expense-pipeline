# Smart Campus Expense and Budget Pipeline

## 1. Problem Statement
Bank statements and personal expense logs are often messy. They contain inconsistent date formats, missing subcategories, internal account transfers, and unformatted merchant notes. This pipeline cleans those messy descriptions, prevents duplicate entries, and organizes expenses into a SQL database for clear monthly budget tracking.

## 2. Input Data
- **Source File:** `data/daily_transactions.csv`
- **Columns:** `Date`, `Mode`, `Category`, `Subcategory`, `Note`,       `Amount`, `Income/Expense`, `Currency`

## 3. Pipeline Workflow & Key Features
- **Data Cleaning & Formatting:** Convert mixed date and timestamp formats into a standard `YYYY-MM-DD` layout, clean up text in the merchant notes (supporting both manual notes and raw bank/UPI strings), and filter out internal `Transfer-Out` records so they do not skew actual Income and Expense totals.
- **Duplicate Prevention:** Create a unique hash ID for each row using a combination of `Date`, `Mode`, `Category`, `Note`, and `Amount` so uploading the same CSV file twice will not create duplicate entries.
- **Error Handling & Quarantine:** Instead of crashing when a row has a broken date or missing amount, the pipeline catches bad rows, saves them in a `rejected_transactions` table with the exact failure reason, and keeps running.
- **Run Logging & Summary:** Track every pipeline execution in a `pipeline_audit_log` table, recording total rows read, rows successfully inserted, rows quarantined, and overall net cash flow (`Income - Expense`).

## 4. Storage & Reporting
- **Database:** A normalized relational database built with SQLite or PostgreSQL.
- **Outputs:** Pre-built SQL views that calculate monthly spending by category, summarize expenses by payment mode, and flag unusually high transactions.

## 5. Out of Scope
- Building a web interface or mobile app.
- Connecting directly to live bank APIs.
