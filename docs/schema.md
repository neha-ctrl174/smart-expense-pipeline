# Database Schema Design

This normalized 5-table relational schema enforces data integrity at the database level using `UNIQUE`, `FOREIGN KEY`, and `CHECK` constraints.

## Entity-Relationship Diagram

```mermaid
erDiagram
    ACCOUNTS ||--o{ TRANSACTIONS : "used_for"
    CATEGORIES ||--o{ TRANSACTIONS : "classifies"
    PIPELINE_AUDIT_LOG ||--o{ REJECTED_TRANSACTIONS : "logs_errors_for"

    ACCOUNTS {
        int account_id PK
        string account_name UK
        string payment_channel
    }

    CATEGORIES {
        int category_id PK
        string category_name
        string subcategory_name
    }

    TRANSACTIONS {
        int transaction_id PK
        string tx_hash UK
        date tx_date
        int account_id FK
        int category_id FK
        string clean_merchant
        string raw_note
        decimal amount
        string tx_type
        string currency
    }

    PIPELINE_AUDIT_LOG {
        int run_id PK
        string file_name
        int rows_read
        int rows_inserted
        int rows_quarantined
        decimal net_cashflow
        timestamp run_timestamp
    }

    REJECTED_TRANSACTIONS {
        int reject_id PK
        int run_id FK
        text raw_row_data
        string error_reason
        timestamp rejected_at
    }
```

## Key Design Decisions
- **Normalization (`accounts` & `categories`):** Separates lookup dimensions from the main `transactions` table to prevent repetitive text anomalies.
- **Idempotency (`tx_hash`):** Enforces a `UNIQUE` constraint on a deterministic hash of `(Date + Mode + Category + Note + Amount)` so re-uploading overlapping CSV files never double-counts expenses.
- **Strict Domain Constraints:** `amount` enforces `NOT NULL` and `CHECK (amount > 0)`; `tx_type` enforces `CHECK (tx_type IN ('Expense', 'Income', 'Transfer-Out'))`.
- **Dead-Letter Queue (`rejected_transactions`):** Captures malformed rows alongside a `run_id` foreign key so bad data is audited rather than crashing the pipeline.
